#include "save.h"
#include "pb_decode.h"
#include "pb_encode.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef _WIN32
#include <windows.h>
#else
#include "platform/legacy_io.h"
#endif

/* Explicit little-endian version. No native struct layout, checksum or length. */
static const unsigned char header[] = {'S','H','A','N','D','S','V','E', 1,0,0,0};

/* All slot operations, including previews and the autosave, go through here.
 * The engine builds drive-relative names like D:MAGIC3.SVE even on Windows. */
static char campaign_directory[1024];

void SetAdventureSaveDirectory(const char *directory)
{
  snprintf(campaign_directory, sizeof(campaign_directory), "%s", directory);
}

static const char *slot_path(const char *path, char *buffer)
{
  if (!campaign_directory[0]) return path;
  if (path[0] && path[1] == ':') path += 2;
  if (strlen(path) != 10 || strpbrk(path, "/\\:")) return NULL;
  if (snprintf(buffer, 1024, "%s/%s", campaign_directory, path) >= 1024) return NULL;
  return buffer;
}

static FILE *open_save(const char *path)
{
  char buffer[1024];
  path = slot_path(path, buffer);
  if (!path) return NULL;
  unsigned char bytes[sizeof(header)];
#ifndef _WIN32
  if (path[0] && path[1] == ':') path += 2;
#endif
  FILE *file = fopen(path, "rb");
  if (file && (fread(bytes, 1, sizeof(bytes), file) != sizeof(bytes) ||
               memcmp(bytes, header, sizeof(bytes)) != 0))
  {
    fclose(file);
    return NULL;
  }
  return file;
}

int AdventureSaveExists(const char *path)
{
  FILE *file = open_save(path);
  if (!file) return 0;
  fclose(file);
  return 1;
}

int ReadAdventureSave(const char *path, sve_Adventure *save)
{
  FILE *file = open_save(path);
  long end;
  int ok = 0;
  if (!file) return 0;
  if (fseek(file, 0, SEEK_END) == 0 && (end = ftell(file)) > (long)sizeof(header) &&
      end <= 4 * 1024 * 1024 && fseek(file, sizeof(header), SEEK_SET) == 0)
  {
    size_t size = (size_t)end - sizeof(header);
    unsigned char *payload = malloc(size);
    if (payload && fread(payload, 1, size, file) == size)
    {
      pb_istream_t input = pb_istream_from_buffer(payload, size);
      ok = pb_decode(&input, sve_Adventure_fields, save);
    }
    free(payload);
  }
  fclose(file);
  return ok;
}

static int write_bytes(const char *path, const unsigned char *bytes, size_t size)
{
  FILE *file = fopen(path, "wb");
  if (!file) return 0;
  int ok = fwrite(bytes, 1, size, file) == size && fflush(file) == 0;
  return fclose(file) == 0 && ok;
}

static int commit_save(const char *path, const unsigned char *bytes, size_t size)
{
  char buffer[1024];
  path = slot_path(path, buffer);
  if (!path) return 0;
#ifndef _WIN32
  if (path[0] && path[1] == ':') path += 2;
#endif
#ifdef __EMSCRIPTEN__
  /* Closing the final path through legacy_io syncs the browser namespace. */
  return write_bytes(path, bytes, size);
#else
#ifndef _WIN32
  char mapped[1024];
  shandalar_map_file_path(path, mapped, sizeof(mapped));
  path = mapped;
#endif
  char temp[1050];
  if (strlen(path) + sizeof(".tmp") > sizeof(temp)) return 0;
  snprintf(temp, sizeof(temp), "%s.tmp", path);
  int ok = write_bytes(temp, bytes, size);
  if (!ok) return 0;
#ifdef _WIN32
  if (ok) ok = MoveFileExA(temp, path, MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH) != 0;
#else
  if (ok) ok = rename(temp, path) == 0;
#endif
  if (!ok) remove(temp);
  return ok;
#endif
}

int WriteAdventureSave(const char *path, const sve_Adventure *save)
{
  size_t size;
  if (!pb_get_encoded_size(&size, sve_Adventure_fields, save)) return 0;
  unsigned char *bytes = malloc(sizeof(header) + size);
  if (!bytes) return 0;
  memcpy(bytes, header, sizeof(header));
  pb_ostream_t output = pb_ostream_from_buffer(bytes + sizeof(header), size);
  int ok = pb_encode(&output, sve_Adventure_fields, save) &&
           commit_save(path, bytes, sizeof(header) + output.bytes_written);
  free(bytes);
  return ok;
}
