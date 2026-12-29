#include <cstdio>
#include <csetjmp>
#include <vector>
#include <jpeglib.h>

namespace {
struct Conversion {
    jpeg_error_mgr error;
    jmp_buf failure;
    jpeg_decompress_struct input;
    jpeg_compress_struct output;
    jpeg_destination_mgr destination;
    std::vector<char> *buffer;
};

void fail(j_common_ptr codec)
{
    longjmp(static_cast<Conversion *>(codec->client_data)->failure, 1);
}

// Keep the codec state and output vector in the caller so longjmp cannot
// bypass destructors or invalidate the state needed by jpeg_destroy_*.
bool convert(Conversion &state, const std::vector<char> &bytes, std::vector<char> &result)
{
    auto &in = state.input;
    auto &out = state.output;
    in.err = out.err = jpeg_std_error(&state.error);
    state.error.error_exit = fail;
    state.error.emit_message = [](j_common_ptr c, int level) { if (level < 0) fail(c); };
    in.client_data = out.client_data = &state;
    if (setjmp(state.failure)) return false;
    jpeg_create_decompress(&in);
    jpeg_mem_src(&in, (const unsigned char *)bytes.data(), (unsigned long)bytes.size());
    if (jpeg_read_header(&in, TRUE) != JPEG_HEADER_OK || !in.progressive_mode ||
        in.data_precision != 8 || in.image_width > 4096 || in.image_height > 4096 ||
        (in.jpeg_color_space != JCS_YCbCr && in.jpeg_color_space != JCS_GRAYSCALE))
        return false;
    auto coefficients = jpeg_read_coefficients(&in);
    jpeg_create_compress(&out);
    jpeg_copy_critical_parameters(&in, &out);
    // Preserve quantized coefficients. Abort if the result exceeds the
    // loader's size limit rather than replacing a usable original.
    state.buffer = &result;
    result.resize(bytes.size() + (4194304 - bytes.size() < 32768 ? 0 : 32768));
    out.dest = &state.destination;
    out.dest->init_destination = [](j_compress_ptr) {};
    out.dest->term_destination = [](j_compress_ptr) {};
    out.dest->empty_output_buffer = [](j_compress_ptr c) -> boolean {
        auto &buffer = *static_cast<Conversion *>(c->client_data)->buffer;
        size_t used = buffer.size();
        if (used >= 4194304) fail((j_common_ptr)c);
        buffer.resize(used > 2097152 ? 4194304 : used * 2);
        c->dest->next_output_byte = (JOCTET *)buffer.data() + used;
        c->dest->free_in_buffer = buffer.size() - used;
        return TRUE;
    };
    out.dest->next_output_byte = (JOCTET *)result.data();
    out.dest->free_in_buffer = result.size();
    jpeg_write_coefficients(&out, coefficients);
    jpeg_finish_compress(&out);
    result.resize(result.size() - state.destination.free_in_buffer);
    return jpeg_finish_decompress(&in);
}
}

bool baseline_crop(std::vector<char> &bytes)
{
    if (bytes.empty() || bytes.size() > 4194304) return false;
    Conversion state{};
    std::vector<char> result;
    bool changed = convert(state, bytes, result);
    jpeg_destroy_compress(&state.output);
    jpeg_destroy_decompress(&state.input);
    if (changed) bytes.swap(result);
    return changed;
}
