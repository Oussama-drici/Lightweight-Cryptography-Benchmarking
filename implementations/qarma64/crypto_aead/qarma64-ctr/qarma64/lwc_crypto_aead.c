#include "qarma64.h"
#include "api.h"
#include <string.h>
#include "../../lwc_crypto_aead.h"

static uint64 load64(const unsigned char *p) {
    uint64 r = 0;
    for (int i = 0; i < 8; i++) r |= ((uint64)p[i] << (8 * (7 - i)));
    return r;
}

static void store64(unsigned char *p, uint64 v) {
    for (int i = 0; i < 8; i++) p[i] = (v >> (8 * (7 - i))) & 0xFF;
}

int crypto_aead_encrypt(unsigned char* c, unsigned long long* clen,
	const unsigned char* m, unsigned long long mlen,
	const unsigned char* ad, unsigned long long adlen,
	const unsigned char* nsec,
	const unsigned char* npub,
	const unsigned char* k)
{
	uint64 w0 = load64(k);
	uint64 k0 = load64(k + 8);
	uint64 tweak = load64(npub);
	uint64 counter = 0;

	unsigned long long i;
	for (i = 0; i < mlen; i += 8) {
		uint64 block = qarma64_enc(counter++, tweak, w0, k0, 7);
		unsigned int chunk = (mlen - i > 8) ? 8 : (unsigned int)(mlen - i);
        unsigned char ks[8];
        store64(ks, block);
		for (unsigned int j = 0; j < chunk; j++) {
			c[i + j] = m[i + j] ^ ks[j];
		}
	}
	*clen = mlen;
	return 0;
}

int crypto_aead_decrypt(unsigned char* m, unsigned long long* mlen,
	unsigned char* nsec,
	const unsigned char* c, unsigned long long clen,
	const unsigned char* ad, unsigned long long adlen,
	const unsigned char* npub,
	const unsigned char* k)
{
	return crypto_aead_encrypt(m, mlen, c, clen, ad, adlen, nsec, npub, k);
}

aead_ctx lwc_aead_cipher = {
	"qarma64-ctr",
	"qarma64",
	CRYPTO_KEYBYTES,
	CRYPTO_NPUBBYTES,
	CRYPTO_ABYTES,
	crypto_aead_encrypt,
	crypto_aead_decrypt
};
