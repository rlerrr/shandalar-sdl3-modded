// -*- c-basic-offset:2 -*-

/* The original version of this read the given filename - likely not Text.res, but UIStrings.txt, Prompts.txt, and so
 * on like Shandalar does - every call, searching for the given header.
 *
 * At some point, someone replaced it with an assembly version that reads Text.res into memory once, and then parses
 * that each call.  It also just zeros out the first eight entries of text_lines[][] if ai_is_speculating.  That
 * version, though, doesn't check to see if it'll overrun its buffers - there's a maximum of 250 lines, each a maximum
 * of 300 chars long - and though it tries to parse \\ into \, \t into tab, and \n into newline, in each case it
 * leaves the second character of the sequence intact (so "\t" becomes "[tab]t", etc).
 *
 * This version isn't limited either in number of lines or length per line, and parses \\ \t \n right.  Further, it
 * does the latter when it reads Text.res instead of each time at retrieval.  The Magic.exe interface enforces the
 * line and length limits, though, since it's specified to copy into a static array; that's done safely, and an
 * alternative interface is provided which isn't limited, and returns the strings directly besides (so they can be
 * shallow-copied).  For both interfaces, 250 empty strings are returned during ai speculation. */

#include <errno.h>
#include <stdio.h>
#include <string.h>

#include "manalink.h"
#include "platform/file_io.h"
#include "platform/asset_manager.h"

typedef struct
{
  const char* key;
  int num;
  const char** lines;
} LoadText;

static LoadText* loadtexts = NULL;
static int num_loadtexts = 0;

/* Destructively read a line from raw_file, stopping at the first \n, converting it to \0, and advancing raw_file past
 * it.  Returns the "read" line, which is always equal to *raw_file as originally provided.
 * If no newline character is found, returns NULL - this implies the last line is *lost* if there are any characters
 * the last newline and eof. */
static char*
destr_read_a_line(char** raw_file)
{
  char* nl = strchr(*raw_file, '\n');
  if (!nl)	// eof
	return NULL;

  char* rval = *raw_file;
  *nl = '\0';
  *raw_file = nl + 1;
  return rval;
}

static void
load_text_stash(const char* filename, LoadText** out_loadtexts, int* out_num_loadtexts)
{
  char* raw_file;
  {
	char path[500];
	if (!shandalar_assets_join_path(path, sizeof(path), filename))
      fatal("Resource path is too long: %s", filename);
	SDL_IOStream* file = shandalar_open_file_io(path, "rb");
	if (!file)
	  fatal("Couldn't open \"%s\": %s", path, strerror(errno));

	shandalar_io_seek(file, 0, SEEK_END);
	int filesize = SDL_TellIO(file);
	raw_file = malloc(filesize + 2);
	if (!raw_file)
	  fatal("Couldn't malloc %d bytes for raw_file", filesize + 2);

	shandalar_io_rewind(file);
	int len = (int)shandalar_io_read(raw_file, 1, filesize, file);
    shandalar_io_close(file);
    int used = 0;
    for (int i = 0; i < len; ++i)
      if (raw_file[i] != '\r') raw_file[used++] = raw_file[i];
    len = used;
	raw_file[len] = '\n';	// ensure last line ends in a newline, to make things simpler later
	raw_file[len + 1] = '\0';
  }

  int max_keys = 600;	// currently 474 in Text.res
  int num_keys = 0;
  LoadText* lt = malloc(max_keys * sizeof(LoadText));
  if (!lt)
	fatal("Couldn't malloc %d*%d entries for LoadText", max_keys, sizeof(LoadText));

  char* line;
  while ((line = destr_read_a_line(&raw_file)))
	{
	  if (line[0] != '@' || line[1] == '\0')	// not a header, or a blank one - discard input until we find one
		continue;

	  if (num_keys == max_keys)
		{
		  max_keys *= 1.5;
		  lt = realloc(lt, max_keys * sizeof(LoadText));
		  if (!lt)
			fatal("Couldn't realloc %d*%d entries for LoadText", max_keys, sizeof(LoadText));
		}

	  const char* key = line + 1;	// one past the @ we verified was there
	  if (!(line = destr_read_a_line(&raw_file)) || line[0] < '1' || line[0] > '9')
		continue;	// next line isn't a number - discard input until we find the next key

	  LoadText* entry = &lt[num_keys++];
	  entry->key = key;
	  entry->num = atoi(line);
	  entry->lines = malloc(entry->num * sizeof(const char*));
	  if (!entry->lines)
		fatal("Couldn't malloc %d lines for LoadText(\"@%s\")", entry->num, key);

	  int i;
	  for (i = 0; i < entry->num; ++i)
		{
		  line = destr_read_a_line(&raw_file);
		  if (!line)	// eof before all lines for this key read - point the remainder at empty strings
			{
			  int j;
			  for (j = i; j < entry->num; ++j)
				entry->lines[j] = "";
			  break;
			}
		  else
			{
			  /* In-place replacement of "\\" with "\", "\t" with tab, "\n" with newline.  Badly inefficient, but we
			   * only do it once, and they're relatively rare. */
			  char* p = line;
			  char* q;
			  while ((q = strchr(p, '\\')))
				{
				  p = q + 1;

				  char repl;
				  switch (q[1])
					{
					  case '\\':	repl = '\\';	break;
					  case 'n':		repl = '\n';	break;
					  case 't':		repl = '\t';	break;
					  default:						continue;
					}

				  q[0] = repl;
				  p = q + 1;
				  for (q = q + 1; (q[0] = q[1]); ++q)
					{}
				}

			  entry->lines[i] = line;
			}
		}
	}

  // one last entry, to return during AI speculation
  if (num_keys == max_keys)
	{
	  max_keys *= 1.5;
	  lt = realloc(lt, max_keys * sizeof(LoadText));
	  if (!lt)
		fatal("Couldn't realloc %d*%d entries for LoadText", max_keys, sizeof(LoadText));
	}
  LoadText* entry = &lt[num_keys++];
  entry->key = "";
  entry->num = 250;
  entry->lines = malloc(entry->num * sizeof(const char*));
  if (!entry->lines)
	fatal("Couldn't malloc %d lines for LoadText(ai speculation)", entry->num);
  int n;
  for (n = 0; n < 250; ++n)
	entry->lines[n] = "";

  // free excess allocated space - could just realloc() (or even not bother), but that's not guaranteed to shrink
  *out_loadtexts = malloc(num_keys * sizeof(LoadText));
  if (!*out_loadtexts)
	fatal("Couldn't malloc %d*%d entries for LoadText reduction", num_keys, sizeof(LoadText));
  memcpy(*out_loadtexts, lt, num_keys * sizeof(LoadText));
  free(lt);
  *out_num_loadtexts = num_keys;
}

/* As load_text, but returns a pointer to the lines array.  num_lines, if non-NULL, will be changed to the number of
 * lines.  Undefined behavior to read past lines[num_lines - 1], or to write to lines; during AI speculation or if
 * header isn't found, sets num_lines to 0 and points lines at an array of 250 empty strings.  Number of lines and
 * line length aren't limited, and both the text and array pointers are static (i.e., copying the text pointers, or
 * even the returned array pointer, is ok, so long as it's not done during AI speculation). */
const char**
load_text_nocopy(const char* header, int* num_lines /*out*/)
{
  if (!loadtexts)
	load_text_stash("Text.res", &loadtexts, &num_loadtexts);

  if (ai_is_speculating == 1)
	{
	  if (num_lines)
		*num_lines = 0;
	  return loadtexts[num_loadtexts - 1].lines;	// 250 blanks
	}

  /* This could stand to be optimized - especially so we can just use this codepath during ai speculation and not
   * worry about things - but enh. */
  int i;
  for (i = 0; i < num_loadtexts; ++i)
	if (!strcmp(loadtexts[i].key, header))
	  {
		if (num_lines)
		  *num_lines = loadtexts[i].num;
		return loadtexts[i].lines;
	  }

  // not found
  // fatal("No Text.res entry for \"@%s\"", header);	// far too annoying for endusers, give them blanks instead
  if (num_lines)
	*num_lines = 0;
  return loadtexts[num_loadtexts - 1].lines;	// 250 blanks
}

static char last_loadtext_from_file[262] = {0};
static LoadText* loadtexts_from_file = NULL;
static int num_loadtexts_from_file = 0;
/* As load_text_nocopy(), but from an arbitrary file instead of Text.res.  Each call will overwrite the storage used
 * by previous calls, so it's unsafe to stash pointers if something else might call this. */
const char**
load_text_nocopy_from_file(const char* filename, const char* header, int* num_lines /*out*/)
{
  if (ai_is_speculating == 1)
	{
	  if (num_lines)
		*num_lines = 0;

	  /* Yes, from Text.res, not filename - we'll need to load that eventually, and may not ever actually need to load
	   * filename */
	  if (!loadtexts)
		load_text_stash("Text.res", &loadtexts, &num_loadtexts);
	  return loadtexts[num_loadtexts - 1].lines;	// 250 blanks
	}

  if (strncmp(last_loadtext_from_file, filename, 262))
	{
	  strncpy(last_loadtext_from_file, filename, 262);
	  last_loadtext_from_file[261] = '\0';
	  if (loadtexts_from_file)
		free(loadtexts_from_file);
	  load_text_stash(filename, &loadtexts_from_file, &num_loadtexts_from_file);
	}

  int i;
  for (i = 0; i < num_loadtexts_from_file; ++i)
	if (!strcmp(loadtexts_from_file[i].key, header))
	  {
		if (num_lines)
		  *num_lines = loadtexts_from_file[i].num;
		return loadtexts_from_file[i].lines;
	  }

  if (num_lines)
	*num_lines = 0;
  return loadtexts_from_file[num_loadtexts - 1].lines;	// 250 blanks
}

/* Copies up to 250 entries from Text.res after @header to text_lines[][].  Each line may be up to 300 chars long.
 * Prefer load_text_nocopy(), unless you need to change the returned text in-place.  (The ignored parameter was
 * formerly filename; kept to keep the magic.exe interface intact.) */
int
load_text(const char* ignored, const char* header)
{
  int num_lines;
  const char** lines = ignored ? load_text_nocopy_from_file(ignored, header, &num_lines) : load_text_nocopy(header, &num_lines);
  if (num_lines > 250)
	num_lines = 250;

  int i;
  for (i = 0; i < num_lines; ++i)
	snprintf(text_lines[i], 300, "%s", lines[i]);

  for (i = num_lines; i < 249; ++i)
	text_lines[i][0] = '\0';

  return num_lines;
}
