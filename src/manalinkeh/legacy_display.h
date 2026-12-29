#pragma once

// Pass the displayed snapshot and the existing title (52 bytes) and rules
// (400 bytes, or NULL for a small card). Never dispatch game events here.
void describe_legacy_effect(const card_instance_t *inst, char *title, char *rules);
