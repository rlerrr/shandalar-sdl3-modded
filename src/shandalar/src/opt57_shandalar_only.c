#include "platform/file_io.h"
// SHANDALAR-only optimized helpers from the 0x0057xxxx region.
//
// These live in SHANDALAR but not in FACEMAKER, even though SHANDALAR pulls in
// most of the facemaker sidlib sources. Keeping these here prevents FACEMAKER
// from accidentally linking in extra code.

#include <stdio.h>
#include <stdlib.h>
#ifdef _WIN32
#include <io.h>
#else
#include "platform/legacy_io.h"
#endif
#include <string.h>

#ifdef MODERN_FIXES
#include "platform/winuser_compat.h"
#else
#include <windows.h>
#endif

#include "cardartlib/src/assert.h"
#include "drawcardlib/src/pic.h"
#include "facemaker/src/facemaker_types.h"
#include "shandalar_internal.h"

#ifdef _WIN32
#undef _fileno
#endif

// FUNCTION: SHANDALAR 0x0057b7a0
int ReadSpriteEntryPointersWithLimit(EncodedImage **out_entry_ptrs, char *sprite_path, int max_entries)
{
  SDL_IOStream *_File;
  int iVar1;
  int _Size;
  int *_DstBuf;
  int iVar2;

  iVar2 = 0;
  _File = shandalar_open_file_io(sprite_path, "rb");
  assert(_File != NULL, "D:\\NewMagic\\sources\\sidlib\\sprite.c", 0xc5,
         "Could not open Sprite File %s\n", sprite_path);
  _Size = (int)SDL_GetIOSize(_File);
  _DstBuf = malloc(_Size);
  shandalar_io_read(_DstBuf, 1, _Size, _File);
  shandalar_io_close(_File);

  iVar1 = *_DstBuf;
  if (iVar1 != -1)
  {
    do
    {
      if (max_entries <= iVar2)
      {
        break;
      }
      *out_entry_ptrs = (EncodedImage *)_DstBuf;
      out_entry_ptrs = out_entry_ptrs + 1;
      iVar2 = iVar2 + 1;
      _DstBuf = (int *)((unsigned char *)_DstBuf + *_DstBuf);
      iVar1 = *_DstBuf;
    } while (iVar1 != -1);
  }
  return iVar2;
}
