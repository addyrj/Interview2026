#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

/* Fixture format: version, signed big-endian reading, quality (1 = valid). */
struct sample {
    int32_t millivolts;
    bool valid;
};

static bool decode_sample(const uint8_t *frame, size_t length, struct sample *sample)
{
    if (frame == NULL || sample == NULL || length != 4 || frame[0] != 1 ||
        frame[3] > 1) {
        return false;
    }

    const uint16_t raw = ((uint16_t)frame[1] << 8) | frame[2];
    sample->millivolts = raw >= 32768u ? (int32_t)raw - 65536 : (int32_t)raw;
    sample->valid = frame[3] == 1;
    return true;
}

int main(void)
{
    const uint8_t positive[] = {1, 0x04, 0xd2, 1};
    const uint8_t negative[] = {1, 0xff, 0x9c, 0};
    const uint8_t unknown_version[] = {2, 0, 1, 1};
    const uint8_t unknown_quality[] = {1, 0, 1, 2};
    struct sample reading;

    assert(decode_sample(positive, sizeof positive, &reading));
    assert(reading.millivolts == 1234 && reading.valid);
    assert(decode_sample(negative, sizeof negative, &reading));
    assert(reading.millivolts == -100 && !reading.valid);
    assert(!decode_sample(unknown_version, sizeof unknown_version, &reading));
    assert(!decode_sample(unknown_quality, sizeof unknown_quality, &reading));
    assert(!decode_sample(positive, sizeof positive - 1, &reading));

    puts("Sample decoder checks passed");
    return 0;
}
