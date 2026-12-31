#ifndef SHANDALAR_ADVENTURE_SAVE_H
#define SHANDALAR_ADVENTURE_SAVE_H

#include "adventure.pb.h"

int AdventureSaveExists(const char *path);
void SetAdventureSaveDirectory(const char *directory);
int WriteAdventureSave(const char *path, const sve_Adventure *save);
int ReadAdventureSave(const char *path, sve_Adventure *save);

int CaptureAdventure(sve_Adventure *save);
int ValidateAdventure(const sve_Adventure *save, int *resolved_ids);
void RestoreAdventure(const sve_Adventure *save, const int *resolved_ids);

#endif
