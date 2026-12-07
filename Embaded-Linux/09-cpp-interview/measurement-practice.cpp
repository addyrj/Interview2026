#include <cstdint>
#include <iostream>
#include <memory>
#include <optional>
#include <vector>

struct Reading {
    std::int32_t millivolts;
    bool valid;
};

std::optional<Reading> decode(const std::vector<std::uint8_t>& frame)
{
    constexpr std::size_t frame_size = 4;
    if (frame.size() != frame_size || frame[0] != 1 || frame[3] > 1) {
        return std::nullopt;
    }

    const std::uint16_t raw = (static_cast<std::uint16_t>(frame[1]) << 8)
        | frame[2];
    const auto millivolts = static_cast<std::int32_t>(raw)
        - (raw >= 0x8000 ? 65536 : 0);
    return Reading{millivolts, frame[3] == 1};
}

class SampleSource {
public:
    virtual ~SampleSource() = default;
    virtual std::vector<std::uint8_t> frame() const = 0;
};

class FixtureSource final : public SampleSource {
public:
    std::vector<std::uint8_t> frame() const override
    {
        return {1, 0x04, 0xd2, 1};
    }
};

int main()
{
    const std::unique_ptr<SampleSource> source = std::make_unique<FixtureSource>();
    const auto positive = decode(source->frame());
    const auto negative = decode({1, 0xff, 0x9c, 0});
    const auto minimum = decode({1, 0x80, 0x00, 1});

    if (!positive || positive->millivolts != 1234 || !positive->valid ||
        !negative || negative->millivolts != -100 || negative->valid ||
        !minimum || minimum->millivolts != -32768 ||
        decode({1, 0x04, 0xd2}) || decode({2, 0, 0, 1}) ||
        decode({1, 0, 0, 2})) {
        std::cerr << "Measurement check failed\n";
        return 1;
    }

    std::cout << "C++ measurement checks passed\n";
    return 0;
}
