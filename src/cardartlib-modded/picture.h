#pragma once

#include <SDL3/SDL.h>
#include <SDL3_image/SDL_image.h>

// A .pic suffix is not a format. Probe without consuming the stream so
// callers can distinguish malformed replacement art from legacy data.
static inline bool picture_has_image_header(SDL_IOStream *io)
{
  Uint8 header[8];
  size_t n = SDL_ReadIO(io, header, sizeof(header));
  SDL_SeekIO(io, 0, SDL_IO_SEEK_SET);
  return (n >= 2 && header[0] == 'B' && header[1] == 'M') ||
         (n >= 3 && header[0] == 0xff && header[1] == 0xd8 && header[2] == 0xff) ||
         (n == 8 && !SDL_memcmp(header, "\x89PNG\r\n\x1a\n", 8));
}

// Takes ownership. SDL_image is built without BMP support on some targets.
static inline SDL_Surface *picture_decode_image(SDL_IOStream *io)
{
  SDL_Surface *image = IMG_Load_IO(io, false);
  if (!image && SDL_SeekIO(io, 0, SDL_IO_SEEK_SET) == 0)
    image = SDL_LoadBMP_IO(io, false);
  SDL_CloseIO(io);
  return image;
}
