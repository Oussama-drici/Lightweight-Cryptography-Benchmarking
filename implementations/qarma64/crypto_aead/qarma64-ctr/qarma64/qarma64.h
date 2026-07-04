#ifndef QARMA64_H
#define QARMA64_H

#include <stdint.h>

typedef uint64_t uint64;

uint64 qarma64_enc(uint64 plaintext, uint64 tweak, uint64 w0, uint64 k0, int rounds);
uint64 qarma64_dec(uint64 ciphertext, uint64 tweak, uint64 w0, uint64 k0, int rounds);

#endif
