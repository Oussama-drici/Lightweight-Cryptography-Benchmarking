//
// NIST-developed software is provided by NIST as a public service.
// You may use, copy and distribute copies of the software in any medium,
// provided that you keep intact this entire notice. You may improve, 
// modify and create derivative works of the software or any portion of
// the software, and you may copy and distribute such modifications or
// works. Modified works should carry a notice stating that you changed
// the software and should note the date and nature of any such change.
// Please explicitly acknowledge the National Institute of Standards and 
// Technology as the source of the software.
//

#pragma once

#include <Arduino.h>
#include <avr/interrupt.h>

/**
 * @brief Simple cycle-accurate timer using Timer1 (16-bit) for AVR with 32-bit extension.
 */

#if defined(__AVR__)

// Global overflow counter for Timer1
extern volatile uint16_t timer1_overflows;

class timer_cycles {
public:
    timer_cycles(uint32_t& output) : _output(output) {
        start_ticks = get_ticks_internal();
    }

    ~timer_cycles() {
        uint32_t end_ticks = get_ticks_internal();
        _output = end_ticks - start_ticks;
    }

    static void init() {
        // Initial setup of Timer1: Normal mode, no prescaler, enable overflow interrupt
        TCCR1A = 0;
        TCCR1B = 0; // Stopped for now
        TCNT1 = 0;
        timer1_overflows = 0;
        TIMSK1 |= (1 << TOIE1);
        TCCR1B |= (1 << CS10); // Start with no prescaler
        sei(); // Ensure interrupts are on
    }

    static const char *name() {
        return "cycles";
    }

private:
    uint32_t &_output;
    uint32_t start_ticks;

    uint32_t get_ticks_internal() {
        uint16_t ovf1, ovf2;
        uint16_t t;
        
        // Atomic read of overflows and TCNT1
        do {
            ovf1 = timer1_overflows;
            t = TCNT1;
            ovf2 = timer1_overflows;
        } while (ovf1 != ovf2);
        
        return ((uint32_t)ovf1 << 16) | t;
    }
};

#endif
