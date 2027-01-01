#ifndef SHANDALAR_ASSET_MANAGER_H
#define SHANDALAR_ASSET_MANAGER_H

#ifdef __cplusplus
extern "C" {
#endif

typedef enum ShandalarAssetState {
  SHANDALAR_ASSET_NOT_REQUESTED = 0,
  SHANDALAR_ASSET_PENDING = 1,
  SHANDALAR_ASSET_READY = 2,
  SHANDALAR_ASSET_ERROR = 3
} ShandalarAssetState;

void shandalar_assets_set_root(const char *root);
void shandalar_assets_set_fetch_enabled(int enabled);
const char *shandalar_assets_root(void);
int shandalar_assets_join_path(char *out, unsigned int out_size, const char *relative_path);
ShandalarAssetState shandalar_assets_prefetch(const char *relative_path);
ShandalarAssetState shandalar_assets_fetch_blocking(const char *relative_path);
/* Require the original file even if a mounted campaign provides the same path. */
ShandalarAssetState shandalar_assets_fetch_base_blocking(const char *relative_path);
ShandalarAssetState shandalar_assets_state(const char *relative_path);
int shandalar_assets_is_ready(const char *relative_path);
void shandalar_assets_update(void);
/* Changes when a download finishes, after any successful write/validation.
 * Failures also wake consumers waiting for a free request slot. */
unsigned int shandalar_assets_revision(void);
void shandalar_assets_notify_change(void);
int shandalar_assets_fetch_enabled(void);
const char *shandalar_assets_last_error(void);

ShandalarAssetState shandalar_assets_prefetch_facemaker_art(void);

#ifdef __cplusplus
}
#endif

#endif
