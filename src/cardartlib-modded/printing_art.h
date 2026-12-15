#pragma once
#ifdef __cplusplus
extern "C" {
#endif
void CardArtSetPrintingResolver(int (*resolver)(int, int));
int CardArtResolveExpansion(int csvid, int *version, int expansion);
int CardArtHidden(int csvid);
const char *CardArtArtist(int csvid, int version);
#ifdef __cplusplus
}
#endif
