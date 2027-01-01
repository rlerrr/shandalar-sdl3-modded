#include "platform/asset_manager.h"
#include "platform/mod_overlay.h"
#include "platform/profile_cache.h"

#include <ctype.h>
#include <stdio.h>
#include <string.h>
#include <SDL3/SDL_atomic.h>

#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#include <emscripten/fetch.h>
#include <errno.h>
#include <sys/stat.h>
#endif

/* Requests only need tracking while an asynchronous fetch is in flight or
 * until its terminal state is observed. This is a concurrency limit, not a
 * limit on the number of distinct assets used during the process lifetime. */
#define ASSET_REQUEST_LIMIT 64

typedef struct AssetRequest
{
  char relative_path[260];
  ShandalarAssetState state;
  double start_time;
} AssetRequest;

static char g_asset_root[512] = ".";
static int g_fetch_enabled = 1;
void shandalar_assets_set_fetch_enabled(int enabled) { g_fetch_enabled = enabled; }
static char g_last_error[512];
static AssetRequest g_requests[ASSET_REQUEST_LIMIT];
static SDL_AtomicInt g_asset_revision;

unsigned int shandalar_assets_revision(void) { return SDL_GetAtomicInt(&g_asset_revision); }
void shandalar_assets_notify_change(void) { SDL_AddAtomicInt(&g_asset_revision, 1); }
int shandalar_assets_fetch_enabled(void) { return g_fetch_enabled; }

#ifdef __EMSCRIPTEN__
static void lowercase_path(char *path);
#endif

static void normalize_slashes(char *path)
{
  while (*path)
  {
    if (*path == '\\')
      *path = '/';
    ++path;
  }
}

static int case_insensitive_equal(const char *a, const char *b)
{
  while (*a && *b)
  {
    if (tolower((unsigned char)*a) != tolower((unsigned char)*b))
      return 0;
    ++a;
    ++b;
  }
  return *a == *b;
}

static int case_insensitive_starts_with(const char *text, const char *prefix)
{
  while (*prefix)
  {
    if (tolower((unsigned char)*text) != tolower((unsigned char)*prefix))
      return 0;
    ++text;
    ++prefix;
  }
  return 1;
}

#ifdef __EMSCRIPTEN__
static void set_status(const char *status)
{
  char escaped[1024];
  char script[1200];
  size_t i;
  size_t out = 0;

  if (!status)
    status = "";

  for (i = 0; status[i] && out + 2 < sizeof(escaped); ++i)
  {
    if (status[i] == '\\' || status[i] == '\'')
      escaped[out++] = '\\';
    escaped[out++] = status[i];
  }
  escaped[out] = '\0';

  snprintf(script, sizeof(script),
           "if (typeof Module !== 'undefined' && Module.setStatus) Module.setStatus('%s');",
           escaped);
  emscripten_run_script(script);
}
#else
static void set_status(const char *status)
{
  (void)status;
}
#endif

static AssetRequest *find_request(const char *relative_path)
{
  int i;
  char normalized[260];
  snprintf(normalized, sizeof(normalized), "%s", relative_path ? relative_path : "");
  normalize_slashes(normalized);
  for (i = 0; i < ASSET_REQUEST_LIMIT; ++i)
  {
    if (g_requests[i].relative_path[0] && strcmp(g_requests[i].relative_path, normalized) == 0)
      return &g_requests[i];
  }
  return 0;
}

static AssetRequest *alloc_request(const char *relative_path)
{
  int i;
  AssetRequest *reclaimable = 0;
  char normalized[260];
  snprintf(normalized, sizeof(normalized), "%s", relative_path ? relative_path : "");
  normalize_slashes(normalized);
  for (i = 0; i < ASSET_REQUEST_LIMIT; ++i)
  {
    if (!g_requests[i].relative_path[0])
    {
      snprintf(g_requests[i].relative_path, sizeof(g_requests[i].relative_path), "%s", normalized);
      g_requests[i].state = SHANDALAR_ASSET_NOT_REQUESTED;
      return &g_requests[i];
    }
    if (!reclaimable && g_requests[i].state != SHANDALAR_ASSET_PENDING)
      reclaimable = &g_requests[i];
  }
  if (reclaimable)
  {
    memset(reclaimable, 0, sizeof(*reclaimable));
    snprintf(reclaimable->relative_path, sizeof(reclaimable->relative_path), "%s", normalized);
    return reclaimable;
  }
  snprintf(g_last_error, sizeof(g_last_error),
           "too many asset fetches in flight (limit %d)", ASSET_REQUEST_LIMIT);
  return NULL;
}

void shandalar_assets_set_root(const char *root)
{
  shandalar_profile_cache_clear();
  snprintf(g_asset_root, sizeof(g_asset_root), "%s", (root && root[0]) ? root : ".");
  normalize_slashes(g_asset_root);
#ifdef __EMSCRIPTEN__
  mkdir(g_asset_root, 0777);
#endif
}

const char *shandalar_assets_root(void) { return g_asset_root; }

int shandalar_assets_join_path(char *out, unsigned int out_size, const char *relative_path)
{
  if (!out || !out_size || !relative_path)
    return 0;
  snprintf(out, out_size, "%s/%s", g_asset_root, relative_path);
  normalize_slashes(out);
  return 1;
}

static int validate_asset_file(const char *path, const char *relative_path)
{
  FILE *f;
  int valid = 1;
  long file_size;
  f = fopen(path, "rb");
  if (!f)
    return 0;
  fseek(f, 0, SEEK_END);
  file_size = ftell(f);
  fseek(f, 0, SEEK_SET);
  {
    const char *ext = strrchr(relative_path, '.');
    if (ext && case_insensitive_equal(ext, ".pcx"))
    {
      unsigned char header[4];
      valid = (fread(header, 1, sizeof(header), f) == sizeof(header)) &&
              header[0] == 0x0a && header[1] <= 5 && header[3] == 8;
    }
    else if (!ext && case_insensitive_starts_with(relative_path, "FaceArt/"))
    {
      int first_sprite_size = 0;
      valid = file_size >= 16 &&
              fread(&first_sprite_size, 1, sizeof(first_sprite_size), f) == sizeof(first_sprite_size) &&
              first_sprite_size >= 16 && first_sprite_size <= file_size;
    }
  }
  fclose(f);
  if (!valid)
    remove(path);
  return valid;
}

static int asset_file_exists(const char *relative_path, int allow_mod)
{
  char path[1024];
  if (!shandalar_assets_join_path(path, sizeof(path), relative_path))
    return 0;
  if (allow_mod && shandalar_mod_contains(path))
    return 1;
  if (validate_asset_file(path, relative_path))
    return 1;
#ifdef __EMSCRIPTEN__
  {
    char *filename = strrchr(path, '/');
    if (filename)
    {
      char *p = filename + 1;
      while (*p) { *p = (char)tolower((unsigned char)*p); ++p; }
      if (validate_asset_file(path, relative_path))
        return 1;
    }
  }
  lowercase_path(path);
  return validate_asset_file(path, relative_path);
#else
  return 0;
#endif
}

#ifdef __EMSCRIPTEN__
static int ensure_parent_directories(const char *path)
{
  char parent[1024];
  char *cursor;
  char *slash;

  if (!path)
    return 0;
  snprintf(parent, sizeof(parent), "%s", path);
  slash = strrchr(parent, '/');
  if (!slash)
    return 1;
  *slash = '\0';

  cursor = parent;
  if (*cursor == '/')
    ++cursor;
  while ((cursor = strchr(cursor, '/')) != NULL)
  {
    *cursor = '\0';
    if (parent[0] != '\0')
      mkdir(parent, 0777);
    *cursor++ = '/';
  }
  if (parent[0] != '\0')
    mkdir(parent, 0777);
  return 1;
}

static int write_fetch_to_file(const char *path, const void *data, size_t size)
{
  FILE *file = fopen(path, "wb");
  if (!file && ensure_parent_directories(path))
    file = fopen(path, "wb");
  if (!file)
    return 0;
  if (fwrite(data, 1, size, file) != size)
  {
    fclose(file);
    return 0;
  }
  fclose(file);
  return 1;
}

static void lowercase_path(char *path)
{
  while (*path)
  {
    *path = (char)tolower((unsigned char)*path);
    ++path;
  }
}

static void fetch_succeeded(emscripten_fetch_t *fetch)
{
  AssetRequest *request = (AssetRequest *)fetch->userData;
  if (request)
  {
    char path[1024];
    shandalar_assets_join_path(path, sizeof(path), request->relative_path);
    if (fetch->status < 200 || fetch->status >= 300)
    {
      request->state = SHANDALAR_ASSET_ERROR;
      snprintf(g_last_error, sizeof(g_last_error), "failed to fetch %s: HTTP %d", fetch->url, fetch->status);
    }
    else
    {
      if (!write_fetch_to_file(path, fetch->data, (size_t)fetch->numBytes))
      {
        request->state = SHANDALAR_ASSET_ERROR;
        snprintf(g_last_error, sizeof(g_last_error), "failed to write %s: errno %d", path, errno);
      }
      else if (!asset_file_exists(request->relative_path, 0))
      {
        request->state = SHANDALAR_ASSET_ERROR;
        snprintf(g_last_error, sizeof(g_last_error), "failed to validate %s: errno %d", path, errno);
      }
      else
      {
        request->state = SHANDALAR_ASSET_READY;
      }
    }
  }
  shandalar_assets_notify_change();
  emscripten_fetch_close(fetch);
}

static void fetch_failed(emscripten_fetch_t *fetch)
{
  AssetRequest *request = (AssetRequest *)fetch->userData;
  if (request)
    request->state = SHANDALAR_ASSET_ERROR;
  snprintf(g_last_error, sizeof(g_last_error), "failed to fetch %s: HTTP %d", fetch->url, fetch->status);
  shandalar_assets_notify_change();
  emscripten_fetch_close(fetch);
}
#endif

static ShandalarAssetState prefetch_asset(const char *relative_path, int allow_mod)
{
  AssetRequest *request;
  if (!relative_path || !relative_path[0])
    return SHANDALAR_ASSET_ERROR;
  request = find_request(relative_path);
  if (request && request->state == SHANDALAR_ASSET_PENDING)
    return request->state;
  if (asset_file_exists(relative_path, allow_mod))
  {
    if (request)
      memset(request, 0, sizeof(*request));
    return SHANDALAR_ASSET_READY;
  }
  if (!g_fetch_enabled) return SHANDALAR_ASSET_ERROR;
  if (!request)
    request = alloc_request(relative_path);
  if (!request)
    return SHANDALAR_ASSET_ERROR;
#ifdef __EMSCRIPTEN__
  {
    char url[1024];
    emscripten_fetch_attr_t attr;
    shandalar_assets_join_path(url, sizeof(url), request->relative_path);
    lowercase_path(url);
    request->start_time = emscripten_get_now();
    emscripten_fetch_attr_init(&attr);
    strcpy(attr.requestMethod, "GET");
    attr.attributes = EMSCRIPTEN_FETCH_LOAD_TO_MEMORY | EMSCRIPTEN_FETCH_PERSIST_FILE;
    attr.onsuccess = fetch_succeeded;
    attr.onerror = fetch_failed;
    attr.userData = request;
    request->state = SHANDALAR_ASSET_PENDING;
    if (!emscripten_fetch(&attr, url))
    {
      request->state = SHANDALAR_ASSET_ERROR;
      snprintf(g_last_error, sizeof(g_last_error), "could not start fetch for %s", url);
    }
    return request->state;
  }
#else
  snprintf(g_last_error, sizeof(g_last_error), "asset not found: %s", request->relative_path);
  request->state = SHANDALAR_ASSET_ERROR;
  return request->state;
#endif
}

ShandalarAssetState shandalar_assets_prefetch(const char *relative_path)
{
  return prefetch_asset(relative_path, 1);
}

static ShandalarAssetState fetch_blocking(const char *relative_path, int allow_mod)
{
  ShandalarAssetState state = prefetch_asset(relative_path, allow_mod);
#ifdef __EMSCRIPTEN__
  {
    int status_shown = 0;
    while (state == SHANDALAR_ASSET_PENDING)
    {
      emscripten_sleep(1);
      state = shandalar_assets_state(relative_path);
      if (!status_shown && state == SHANDALAR_ASSET_PENDING)
      {
        AssetRequest *req = find_request(relative_path);
        if (req && (emscripten_get_now() - req->start_time) >= 500.0)
        {
          char status[512];
          snprintf(status, sizeof(status), "Loading %s", req->relative_path);
          set_status(status);
          status_shown = 1;
        }
      }
    }
  }
#endif
  set_status("");
  return state;
}

ShandalarAssetState shandalar_assets_fetch_blocking(const char *relative_path)
{
  return fetch_blocking(relative_path, 1);
}

ShandalarAssetState shandalar_assets_fetch_base_blocking(const char *relative_path)
{
  return fetch_blocking(relative_path, 0);
}

ShandalarAssetState shandalar_assets_state(const char *relative_path)
{
  AssetRequest *request = find_request(relative_path);
  if (request)
  {
    ShandalarAssetState state = request->state;
    if (state == SHANDALAR_ASSET_READY || state == SHANDALAR_ASSET_ERROR)
      memset(request, 0, sizeof(*request));
    return state;
  }
  return asset_file_exists(relative_path, 1) ? SHANDALAR_ASSET_READY : SHANDALAR_ASSET_NOT_REQUESTED;
}

int shandalar_assets_is_ready(const char *relative_path)
{
  return shandalar_assets_state(relative_path) == SHANDALAR_ASSET_READY;
}

void shandalar_assets_update(void)
{
  int i;
  for (i = 0; i < ASSET_REQUEST_LIMIT; ++i)
  {
    if (g_requests[i].state == SHANDALAR_ASSET_READY)
      memset(&g_requests[i], 0, sizeof(g_requests[i]));
  }
}
const char *shandalar_assets_last_error(void) { return g_last_error; }
