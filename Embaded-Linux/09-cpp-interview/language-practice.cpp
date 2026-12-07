#include <cassert>
#include <cstdint>
#include <iostream>
#include <memory>
#include <numeric>
#include <vector>

namespace instrument {
struct Reading {
    int millivolts;
};

class SampleSource {
public:
    virtual ~SampleSource() = default;
    virtual Reading read() const = 0;
};

class FixtureSource final : public SampleSource {
public:
    explicit FixtureSource(int millivolts) : reading_{millivolts} {}
    Reading read() const override { return reading_; }

private:
    Reading reading_;
};

std::uint32_t magnitude(std::int32_t value)
{
    const auto wide = static_cast<std::int64_t>(value);
    return static_cast<std::uint32_t>(wide < 0 ? -wide : wide);
}

double magnitude(double value)
{
    return value < 0 ? -value : value;
}
} // namespace instrument

int main()
{
    const std::unique_ptr<instrument::SampleSource> source =
        std::make_unique<instrument::FixtureSource>(-120);
    const instrument::Reading reading = source->read();
    assert(instrument::magnitude(reading.millivolts) == 120);
    assert(instrument::magnitude(-0.5) == 0.5);

    std::vector<int> history;
    history.reserve(4);
    assert(history.empty());
    history.push_back(reading.millivolts);
    history.push_back(30);

    const int total = std::accumulate(history.begin(), history.end(), 0);
    assert(total == -90);
    std::cout << "C++ language checks passed\n";
}
