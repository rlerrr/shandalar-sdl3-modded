#pragma once
#include <list>

// Caller holds the card art lock. Both surfaces use BGRA32.
namespace art_scale {
struct Span {
    int first, last;
    double left, right;
};

// For reduction, integrate the entire destination pixel footprint. For
// enlargement, a unit footprint centered on the sample gives linear weights.
static std::vector<Span> spans(int source, int target)
{
    std::vector<Span> result(target);
    double step = double(source) / target;
    double radius = SDL_max(1.0, step) * 0.5;
    for (int i = 0; i < target; ++i) {
        double center = (i + 0.5) * step;
        double left = SDL_max(0.0, center - radius);
        double right = SDL_min(double(source), center + radius);
        result[i] = {int(left), int(SDL_ceil(right)), left, right};
    }
    return result;
}

static double overlap(const Span& span, int pixel)
{
    return SDL_min(span.right, pixel + 1.0) - SDL_max(span.left, double(pixel));
}

static void resample(SDL_Surface *source, SDL_Rect src, SDL_Surface *dest)
{
    auto columns = spans(src.w, dest->w);
    auto rows = spans(src.h, dest->h);
    for (int y = 0; y < dest->h; ++y) {
        const Span& row = rows[y];
        auto out = static_cast<Uint8*>(dest->pixels) + y * dest->pitch;
        for (const Span& col : columns) {
            double sum[4] = {};
            for (int sy = row.first; sy < row.last; ++sy) {
                double wy = overlap(row, sy);
                const auto pixels = static_cast<const Uint8*>(source->pixels)
                                  + (src.y + sy) * source->pitch + src.x * 4;
                for (int sx = col.first; sx < col.last; ++sx) {
                    double weight = wy * overlap(col, sx);
                    for (int c = 0; c < 4; ++c) sum[c] += pixels[4 * sx + c] * weight;
                }
            }
            double area = (row.right - row.left) * (col.right - col.left);
            for (double value : sum) *out++ = Uint8(value / area + 0.5);
        }
    }
}

struct Entry {
    SDL_Surface *source;
    SDL_Rect src;
    std::unique_ptr<SDL_Surface, decltype(&SDL_DestroySurface)> image;
};
static std::list<Entry> recent;
static size_t bytes;
static constexpr size_t budget = 24 * 1024 * 1024;

static void forget(SDL_Surface *source)
{
    for (auto it = recent.begin(); it != recent.end();) {
        if (it->source == source) {
            bytes -= it->image->pitch * it->image->h;
            it = recent.erase(it);
        } else ++it;
    }
}

static SDL_Surface *get(SDL_Surface *source, SDL_Rect src, int w, int h)
{
    if (w <= 0 || h <= 0 || (w == src.w && h == src.h) ||
        Uint64(w) * h > budget / 4) return nullptr;
    for (auto it = recent.begin(); it != recent.end(); ++it) {
        if (it->source == source && SDL_RectsEqual(&src, &it->src) &&
            it->image->w == w && it->image->h == h) {
            recent.splice(recent.begin(), recent, it);
            return recent.front().image.get();
        }
    }
    SDL_Surface *image = SDL_CreateSurface(w, h, SDL_PIXELFORMAT_BGRA32);
    if (!image) return nullptr;
    resample(source, src, image);
    bytes += image->pitch * h;
    while (!recent.empty() && (bytes > budget || recent.size() >= 128)) {
        auto& oldest = recent.back().image;
        bytes -= oldest->pitch * oldest->h;
        recent.pop_back();
    }
    recent.push_front({source, src, {image, SDL_DestroySurface}});
    return image;
}
}
