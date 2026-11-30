#ifndef SHANDALAR_DAMAGE_PREVENTION_H
#define SHANDALAR_DAMAGE_PREVENTION_H

/* Restriction pass before any prevention mutates a damage packet.
   Reuse its existing STATE_CANNOT_TARGET marker; replacements still run. */
#define EVENT_CHECK_DAMAGE_PREVENTABILITY ((event_t)0x6501)

#endif
