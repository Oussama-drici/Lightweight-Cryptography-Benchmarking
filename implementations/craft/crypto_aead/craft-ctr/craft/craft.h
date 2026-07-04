#ifndef CRAFT_H
#define CRAFT_H

#include <stdint.h>

void Craft_Encrypt_Block(const uint8_t *key, const uint8_t *tweak, const uint8_t *in, uint8_t *out);

#endif
