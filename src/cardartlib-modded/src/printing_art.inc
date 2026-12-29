// Included by main.cpp. Catalog and decoded cache access is serialized by crit.
#include "../printing_art.h"
#ifdef SHANDALAR_BASELINE_CROPS
bool baseline_crop(std::vector<char>&);
#endif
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

#include "printing_index.h"

static void ensure_catalog()
{
    if (catalog_checked || !crops.empty()) return;
    catalog_checked = true;
    PrintingIndex index;
    if (!printing_load(&index, shandalar_open_file_io("printings.bin", "rb"))) return;
    for (Uint32 i = 0; i < index.hidden_count; ++i) {
        int id = printing_u16(index.hidden + 2 * i);
        if (id < SHANDALAR_CARD_DATABASE_CAPACITY) hidden_cards[id] = true;
    }
    for (Uint32 i = 0; i < index.count; ++i) {
        const Uint8 *row = printing_row(&index, i);
        int id = printing_u16(row), flags = printing_u16(row + 2);
        int slot = flags & 1023, expansion = row[8];
        if (id >= SHANDALAR_CARD_DATABASE_CAPACITY || slot > ADVENTURE_DECK_MAX_PRINTING) continue;
        static const char hex[] = "0123456789abcdef";
        std::string uuid;
        for (int j = 0; j < 16; ++j) {
            if (j == 4 || j == 6 || j == 8 || j == 10) uuid += '-';
            uuid += hex[row[9 + j] >> 4];
            uuid += hex[row[9 + j] & 15];
        }
        std::string url = "https://cards.scryfall.io/art_crop/";
        url += (flags & 2048) ? "back/" : "front/";
        url += uuid[0];
        url += '/';
        url += uuid[1];
        url += "/" + uuid + ".jpg";
        Uint32 revision = printing_u32(row + 25);
        if (revision) url += "?" + std::to_string(revision);
        crops[(id << 10) | slot] = {index.strings[printing_u16(row + 4)], url, expansion};
        if (expansion) expansion_slots.emplace((id << 8) | expansion, slot);
        if (flags & 1024) main_slots[id] = slot;
    }
    printing_close(&index);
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
#ifdef SHANDALAR_BASELINE_CROPS
static void stored_crop(emscripten_fetch_t *fetch)
{
    delete static_cast<std::vector<char> *>(fetch->userData);
    emscripten_fetch_close(fetch);
}

// Replace the original under the same revisioned URL, including older
// progressive cache hits. A failed write leaves the original usable.
static void store_baseline(const std::string& url, std::vector<char>& bytes)
{
    auto data = new std::vector<char>();
    data->swap(bytes);
    emscripten_fetch_attr_t attr;
    emscripten_fetch_attr_init(&attr);
    strcpy(attr.requestMethod, "EM_IDB_STORE");
    attr.requestData = data->data();
    attr.requestDataSize = data->size();
    attr.userData = data;
    attr.onsuccess = attr.onerror = stored_crop;
    if (!emscripten_fetch(&attr, url.c_str())) delete data;
}
#endif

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
#ifdef SHANDALAR_BASELINE_CROPS
    else baseline_crop(job->bytes);
#endif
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
#if defined(__EMSCRIPTEN__) && defined(SHANDALAR_BASELINE_CROPS)
            bool converted = baseline_crop(job.bytes);
#endif
            if (job.bytes.empty() || !decode_crop(job.url, SDL_IOFromConstMem(job.bytes.data(), job.bytes.size())))
                retry_after[job.url] = SDL_GetTicks() + 60000;
#if defined(__EMSCRIPTEN__) && defined(SHANDALAR_BASELINE_CROPS)
            else if (converted) store_baseline(job.url, job.bytes);
#elif !defined(__EMSCRIPTEN__)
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
    if (!path.empty()) {
#ifdef SHANDALAR_BASELINE_CROPS
        size_t size = 0;
        if (char *data = static_cast<char *>(SDL_LoadFile(path.c_str(), &size))) {
            std::vector<char> bytes(data, data + size);
            SDL_free(data);
            bool converted = baseline_crop(bytes);
            if (decode_crop(crop.url, SDL_IOFromConstMem(bytes.data(), bytes.size()))) {
                if (converted) {
                    std::string temp = path + ".tmp";
                    if (!SDL_SaveFile(temp.c_str(), bytes.data(), bytes.size()) ||
                        !SDL_RenamePath(temp.c_str(), path.c_str()))
                        SDL_RemovePath(temp.c_str());
                }
                return 1;
            }
        }
#else
        if (decode_crop(crop.url, SDL_IOFromFile(path.c_str(), "rb"))) return 1;
#endif
    }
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
