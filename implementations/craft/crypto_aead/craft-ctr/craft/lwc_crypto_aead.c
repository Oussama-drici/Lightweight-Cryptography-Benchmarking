#include "lwc_crypto_aead.h"
#include "api.h"
#include "craft.h"
#include <string.h>

// Helper to increment counter (little-endian or big-endian? doesn't strictly matter for CTR as long as consistent)
void increment_counter(uint8_t *counter) {
    for (int i = 0; i < 8; i++) {
        counter[i]++;
        if (counter[i] != 0) break;
    }
}

int crypto_aead_encrypt(unsigned char* c, unsigned long long* clen,
	const unsigned char* m, unsigned long long mlen,
	const unsigned char* ad, unsigned long long adlen,
	const unsigned char* nsec,
	const unsigned char* npub,
	const unsigned char* k)
{
    // Mode: CTR with Tweak=Nonce (8 bytes), Input=Counter (8 bytes)
    // Nonce is npub (8 bytes).
    
    unsigned char block_input[8]; // Counter
    unsigned char block_output[8]; // Keystream
    
    *clen = mlen + CRYPTO_ABYTES; // Tag appended
    
    // Prepare Tag (Zero)
    memset(c + mlen, 0, CRYPTO_ABYTES);
    
    // CTR Encryption
    // Initialize Counter to 0
    memset(block_input, 0, 8);
    
    unsigned long long i;
    for (i = 0; i < mlen; i++) {
        if ((i % 8) == 0) {
            // Encrypt new block
            Craft_Encrypt_Block(k, npub, block_input, block_output);
            increment_counter(block_input);
        }
        c[i] = m[i] ^ block_output[i % 8];
    }
    
    return 0;
}

int crypto_aead_decrypt(unsigned char* m, unsigned long long* mlen,
	unsigned char* nsec,
	const unsigned char* c, unsigned long long clen,
	const unsigned char* ad, unsigned long long adlen,
	const unsigned char* npub,
	const unsigned char* k)
{
    // Verify Tag
    if (clen < CRYPTO_ABYTES) return -1;
    
    // Check if tag is all zeros
    const unsigned char *tag = c + clen - CRYPTO_ABYTES;
    int diff = 0;
    for (int i=0; i<CRYPTO_ABYTES; i++) {
        diff |= tag[i];
    }
    if (diff != 0) return -1;
    
    *mlen = clen - CRYPTO_ABYTES;
    
    // CTR Decryption (same as Encryption)
    unsigned char block_input[8];
    unsigned char block_output[8];
    memset(block_input, 0, 8);
    
    for (unsigned long long i = 0; i < *mlen; i++) {
        if ((i % 8) == 0) {
            Craft_Encrypt_Block(k, npub, block_input, block_output);
            increment_counter(block_input);
        }
        m[i] = c[i] ^ block_output[i % 8];
    }
    
    return 0;
}

aead_ctx lwc_aead_cipher = {
	"craft-ctr",
	"craft",
	CRYPTO_KEYBYTES,
	CRYPTO_NPUBBYTES,
	CRYPTO_ABYTES,
	crypto_aead_encrypt,
	crypto_aead_decrypt
};
