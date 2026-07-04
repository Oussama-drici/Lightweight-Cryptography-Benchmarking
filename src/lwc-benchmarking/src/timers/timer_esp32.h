#if defined(LWC_PLATFORM_ESP32S3) || defined(LWC_PLATFORM_ESP32H2)

#include <Arduino.h>

class timer_cycles {

public:

    timer_cycles(uint32_t& output) : _output(output) {

        // Feed WDT before each measurement to prevent Interrupt WDT timeout.
        // noInterrupts() was removed: disabling interrupts for the full duration
        // of a slow cipher call (e.g., Elephant200v2 Keccak-p[200]) causes the
        // ESP32-H2/S3 Interrupt WDT to fire, crashing the device before any
        // Serial output appears. getCycleCount() is valid without disabling
        // interrupts — ISR jitter is negligible vs. cipher execution time.
        yield();

        _start = ESP.getCycleCount();
    }

    ~timer_cycles() {

        _output = ESP.getCycleCount() - _start;
    }

    static const char *name() {
        return "ESP32-Cycle-Count";
    }

private:

    uint32_t &_output;
    volatile uint32_t _start;
};

#endif // LWC_PLATFORM_ESP32H2 || LWC_PLATFORM_ESP32S3
