#pragma once

#include <SDL3/SDL.h>

// PRN1: header, preference-ordered 29-byte rows, hidden IDs, NUL-ended UTF-8 strings.
// PRN2 extends the header with compressed and raw sizes and appends Rarity.dat.
// Decode bytewise because the records are unaligned.
typedef struct {
    Uint8 *data;
    const Uint8 *rows;
    const Uint8 *hidden;
    const char **strings;
    Uint32 count;
    Uint16 hidden_count;
} PrintingIndex;

static inline Uint16 printing_u16(const Uint8 *p)
{
    return (Uint16)(p[0] | (p[1] << 8));
}

static inline Uint32 printing_u32(const Uint8 *p)
{
    return printing_u16(p) | ((Uint32)printing_u16(p + 2) << 16);
}

static inline const Uint8 *printing_row(const PrintingIndex *index, Uint32 i)
{
    return index->rows + (size_t)i * 29;
}

static inline void printing_close(PrintingIndex *index)
{
    SDL_free(index->strings);
    SDL_free(index->data);
}

// Takes ownership of io. Validate all offsets before either consumer uses the index.
static inline int printing_load(PrintingIndex *index, SDL_IOStream *io)
{
    size_t size, header = 12;
    Uint32 i, strings;
    const Uint8 *p, *end;
    if (!io) return 0;
    index->strings = NULL;
    index->data = (Uint8 *)SDL_LoadFile_IO(io, &size, true);
    if (!index->data || size < header) goto invalid;
    if (!SDL_memcmp(index->data, "PRN2", 4)) {
        // This engine reads rarity separately. Exclude the compressed trailer
        // from the string table so both versions share the same validation.
        header = 20;
        if (size < header || printing_u32(index->data + 12) > size - header) goto invalid;
        size -= printing_u32(index->data + 12);
    } else if (SDL_memcmp(index->data, "PRN1", 4)) goto invalid;
    index->rows = index->data + header;
    index->count = printing_u32(index->data + 4);
    index->hidden_count = printing_u16(index->data + 8);
    strings = printing_u16(index->data + 10);
    if (index->count > (size - header) / 29) goto invalid;
    end = index->data + size;
    index->hidden = printing_row(index, index->count);
    if (end - index->hidden < 2 * index->hidden_count) goto invalid;
    p = index->hidden + 2 * index->hidden_count;
    index->strings = (const char **)SDL_malloc(sizeof(char *) * (strings + 1));
    if (!index->strings) goto invalid;
    for (i = 0; i < strings; ++i) {
        index->strings[i] = (const char *)p;
        while (p < end && *p) ++p;
        if (p == end) goto invalid;
        ++p;
    }
    if (p != end) goto invalid;
    for (i = 0; i < index->count; ++i) {
        p = printing_row(index, i);
        if (!(printing_u16(p + 2) & 1023) || printing_u16(p + 4) >= strings ||
            printing_u16(p + 6) >= strings) goto invalid;
    }
    return 1;
invalid:
    printing_close(index);
    return 0;
}
