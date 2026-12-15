// Included by main.cpp. Catalog and decoded cache access is serialized by crit.
#include "../printing_art.h"
#include "platform/mod_overlay.h"
#ifdef __EMSCRIPTEN__
#include <emscripten/fetch.h>
#else
bool download_crop(const std::string&, std::vector<char>&);
#endif

struct Crop {
    std::string artist, url;
    int expansion;
};
static std::unordered_map<int, Crop> crops;
static std::unordered_map<int, int> expansion_slots;
static std::unordered_map<int, int> main_slots;
static bool hidden_cards[SHANDALAR_CARD_DATABASE_CAPACITY];
static bool catalog_checked;
static int (*resolve_slot)(int, int);
static std::unordered_map<std::string, Uint64> retry_after;
// Only remote JPEGs participate. Legacy surfaces retain their own lifetime.
static std::unordered_map<std::string, Uint64> crop_usage;
static Uint64 access_count;

void CardArtSetPrintingResolver(int (*resolver)(int, int)) { resolve_slot = resolver; }

static void read_catalog(const char *path)
{
    SDL_IOStream *io = shandalar_open_file_io(path, "rb");
    if (!io) return;
    char *data = static_cast<char*>(SDL_LoadFile_IO(io, nullptr, true));
    if (!data) return;
    char *lines = nullptr;
    for (char *line = SDL_strtok_r(data, "\r\n", &lines); line;
         line = SDL_strtok_r(nullptr, "\r\n", &lines)) {
        char *fields = nullptr;
        char *id = SDL_strtok_r(line, "\t", &fields);
        char *slot = SDL_strtok_r(nullptr, "\t", &fields);
        if (id && slot && !strcmp(id, "#hidden")) {
            char *end;
            long hidden = strtol(slot, &end, 10);
            if (!*end && hidden >= 0 && hidden < SHANDALAR_CARD_DATABASE_CAPACITY)
                hidden_cards[hidden] = true;
            continue;
        }
        char *primary = SDL_strtok_r(nullptr, "\t", &fields);
        char *artist = SDL_strtok_r(nullptr, "\t", &fields);
        char *url = SDL_strtok_r(nullptr, "\t", &fields);
        char *set = SDL_strtok_r(nullptr, "\t", &fields);
        if (!id || !slot || !primary || !artist || !url ||
            !SDL_strstr(url, ".jpg") || SDL_strstr(url, "https://cards.scryfall.io/art_crop/") != url)
            continue;
        char *end;
        long cid = strtol(id, &end, 10);
        if (*end || cid < 0 || cid >= SHANDALAR_CARD_DATABASE_CAPACITY) continue;
        long number = strtol(slot, &end, 10);
        if (*end || number < 1 || number > ADVENTURE_DECK_MAX_PRINTING) continue;
        long expansion = set ? strtol(set, &end, 10) : 0;
        if (*end || expansion < 0 || expansion > 255) expansion = 0;
        crops[(cid << 10) | number] = {artist, url, int(expansion)};
        // Importer writes preferred variants first. Never overwrite that choice.
        if (expansion) expansion_slots.emplace((cid << 8) | expansion, number);
        if (!strcmp(primary, "1")) main_slots[cid] = number;
    }
    SDL_free(data);
}

static void ensure_catalog()
{
    if (!catalog_checked && crops.empty()) {
        catalog_checked = true;
        read_catalog("printing-art.tsv");
    }
}

int CardArtHidden(int id)
{
    ensure_catalog();
    return id >= 0 && id < SHANDALAR_CARD_DATABASE_CAPACITY && hidden_cards[id];
}

static const Crop *lookup_crop(int id, int version, const std::string& legacy)
{
    if (crops.empty() || id < 0 || id >= SHANDALAR_CARD_DATABASE_CAPACITY ||
        version < 0 || version > ADVENTURE_DECK_MAX_PRINTING || shandalar_mod_contains(legacy.c_str()))
        return nullptr;
    int slot = resolve_slot ? resolve_slot(id, version) : version;
    // Older games can contain local JPEG suffixes or retired printing slots.
    if (slot && !crops.count((id << 10) | slot))
        slot = resolve_slot ? resolve_slot(id, 0) : 0;
    if (!slot || !crops.count((id << 10) | slot)) {
        auto it = main_slots.find(id);
        if (it == main_slots.end()) return nullptr;
        slot = it->second;
    }
    auto it = crops.find((id << 10) | slot);
    return it == crops.end() ? nullptr : &it->second;
}

int CardArtResolveExpansion(int id, int *version, int expansion)
{
    ensure_catalog();
    if (id < 0 || id >= SHANDALAR_CARD_DATABASE_CAPACITY || crops.empty()) return expansion;
    // A specific owned slot wins. Otherwise honor an explicit set preview,
    // then let the campaign resolve slot zero using its configured set rules.
    if (!*version && expansion > 0 && expansion <= 255) {
        auto selected = expansion_slots.find((id << 8) | expansion);
        if (selected != expansion_slots.end() && !shandalar_mod_contains(idToNameFun(id, 0).c_str()))
            *version = selected->second;
    }
    const Crop *crop = lookup_crop(id, *version, idToNameFun(id, *version));
    return crop && crop->expansion ? crop->expansion : expansion;
}

struct CropJob {
    std::string url;
    std::vector<char> bytes;
    SDL_AtomicInt done;
#ifndef __EMSCRIPTEN__
    SDL_Thread *thread;
#else
    emscripten_fetch_t *fetch;
#endif
};
static CropJob jobs[4];

static void finish_crop(CropJob *job)
{
    SDL_SetAtomicInt(&job->done, 1);
    shandalar_assets_notify_change();
}

#ifdef __EMSCRIPTEN__
static void fetched_crop(emscripten_fetch_t *fetch)
{
    auto job = static_cast<CropJob*>(fetch->userData);
    if (fetch->status == 200 && fetch->data && fetch->numBytes <= 4194304)
        job->bytes.assign(fetch->data, fetch->data + fetch->numBytes);
    job->fetch = nullptr;
    emscripten_fetch_close(fetch);
    finish_crop(job);
}
#else
static std::string crop_file(const std::string& url)
{
    static const std::string root = [] {
        char *dir = SDL_GetPrefPath("Shandalar", "CardArt");
        std::string path = dir ? dir : "";
        SDL_free(dir);
        return path;
    }();
    char name[64];
    Uint64 hash = 14695981039346656037ULL;
    for (unsigned char c : url) hash = (hash ^ c) * 1099511628211ULL;
    SDL_snprintf(name, sizeof(name), "%016llx.jpg", (unsigned long long)hash);
    return root.empty() ? "" : root + name;
}

static int SDLCALL fetch_crop(void *context)
{
    auto job = static_cast<CropJob*>(context);
    if (!download_crop(job->url, job->bytes)) job->bytes.clear();
    finish_crop(job);
    return 0;
}
#endif

static bool decode_crop(const std::string& url, SDL_IOStream *io)
{
    if (!io) return false;
    SDL_Surface *image = IMG_LoadJPG_IO(io);
    SDL_CloseIO(io);
    if (!image) return false;
    SDL_Surface *surface = SDL_ConvertSurface(image, SDL_PIXELFORMAT_BGRA32);
    SDL_DestroySurface(image);
    if (!surface) return false;
    // A typical crop is about 1 MiB decoded. Keep long browsing sessions bounded.
    if (crop_usage.size() >= 96) {
        auto oldest = crop_usage.begin();
        for (auto it = crop_usage.begin(); it != crop_usage.end(); ++it)
            if (it->second < oldest->second) oldest = it;
        art_scale::forget(cache->at(oldest->first));
        SDL_DestroySurface(cache->at(oldest->first));
        cache->erase(oldest->first);
        crop_usage.erase(oldest);
    }
    (*cache)[url] = surface;
    crop_usage[url] = ++access_count;
    return true;
}

static void collect_crops(bool shutdown)
{
    for (auto& job : jobs) {
        if (job.url.empty() || (!shutdown && !SDL_GetAtomicInt(&job.done))) continue;
#ifndef __EMSCRIPTEN__
        if (job.thread) SDL_WaitThread(job.thread, nullptr);
        job.thread = nullptr;
#else
        if (job.fetch) emscripten_fetch_close(job.fetch);
        job.fetch = nullptr;
#endif
        if (!shutdown) {
            if (job.bytes.empty() || !decode_crop(job.url, SDL_IOFromConstMem(job.bytes.data(), job.bytes.size())))
                retry_after[job.url] = SDL_GetTicks() + 60000;
#ifndef __EMSCRIPTEN__
            else {
                std::string path = crop_file(job.url);
                if (!path.empty()) SDL_SaveFile(path.c_str(), job.bytes.data(), job.bytes.size());
            }
#endif
        }
        job.bytes.clear();
        job.url.clear();
        SDL_SetAtomicInt(&job.done, 0);
    }
}

// 1 ready, 0 pending, -1 unavailable or in retry cooldown.
static int request_crop(const Crop& crop)
{
    collect_crops(false);
    if (cache->count(crop.url)) {
        crop_usage[crop.url] = ++access_count;
        return 1;
    }
    auto retry = retry_after.find(crop.url);
    if (retry != retry_after.end() && retry->second > SDL_GetTicks()) return -1;
    CropJob *available = nullptr;
    for (auto& job : jobs) {
        if (job.url == crop.url) return 0;
        if (job.url.empty()) available = &job;
    }
#ifndef __EMSCRIPTEN__
    std::string path = crop_file(crop.url);
    if (!path.empty() && decode_crop(crop.url, SDL_IOFromFile(path.c_str(), "rb"))) return 1;
#endif
    if (!shandalar_assets_fetch_enabled()) return -1;
    if (!available) return 0;
    available->url = crop.url;
#ifdef __EMSCRIPTEN__
    emscripten_fetch_attr_t attr;
    emscripten_fetch_attr_init(&attr);
    strcpy(attr.requestMethod, "GET");
    attr.attributes = EMSCRIPTEN_FETCH_LOAD_TO_MEMORY | EMSCRIPTEN_FETCH_PERSIST_FILE;
    attr.onsuccess = attr.onerror = fetched_crop;
    attr.userData = available;
    available->fetch = emscripten_fetch(&attr, crop.url.c_str());
    if (!available->fetch) finish_crop(available);
#else
    available->thread = SDL_CreateThread(fetch_crop, "card-art", available);
    if (!available->thread) finish_crop(available);
#endif
    return 0;
}

const char *CardArtArtist(int id, int version)
{
    EnterCriticalSection(&crit);
    const Crop *crop = lookup_crop(id, version, idToNameFun(id, version));
    const char *artist = crop && cache->count(crop->url) ? crop->artist.c_str() : nullptr;
    LeaveCriticalSection(&crit);
    return artist;
}
