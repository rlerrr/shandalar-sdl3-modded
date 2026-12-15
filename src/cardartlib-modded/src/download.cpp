// Platform headers stay separate from the game's Win32 compatibility types.
#include <string>
#include <vector>
#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <winhttp.h>
#else
#include <curl/curl.h>
#endif

static constexpr size_t limit = 4 * 1024 * 1024;
#ifdef _WIN32
struct InternetHandle {
    HINTERNET value;
    ~InternetHandle() { if (value) WinHttpCloseHandle(value); }
};

bool download_crop(const std::string& url, std::vector<char>& bytes)
{
    InternetHandle session{WinHttpOpen(L"ShandalarSDL/1.0", WINHTTP_ACCESS_TYPE_AUTOMATIC_PROXY,
                                      nullptr, nullptr, 0)};
    if (!session.value) return false;
    WinHttpSetTimeouts(session.value, 5000, 5000, 10000, 10000);
    InternetHandle host{WinHttpConnect(session.value, L"cards.scryfall.io", INTERNET_DEFAULT_HTTPS_PORT, 0)};
    if (!host.value) return false;
    std::wstring path(url.begin() + url.find('/', 8), url.end());
    InternetHandle request{WinHttpOpenRequest(host.value, L"GET", path.c_str(), nullptr,
                                             nullptr, nullptr, WINHTTP_FLAG_SECURE)};
    DWORD status = 0, size = sizeof(status), policy = WINHTTP_OPTION_REDIRECT_POLICY_NEVER;
    if (!request.value ||
        !WinHttpSetOption(request.value, WINHTTP_OPTION_REDIRECT_POLICY, &policy, sizeof(policy)) ||
        !WinHttpSendRequest(request.value, L"Accept: image/jpeg\r\n", -1L, nullptr, 0, 0, 0) ||
        !WinHttpReceiveResponse(request.value, nullptr) ||
        !WinHttpQueryHeaders(request.value, WINHTTP_QUERY_STATUS_CODE | WINHTTP_QUERY_FLAG_NUMBER,
                             nullptr, &status, &size, nullptr) || status != 200) return false;
    char buffer[16384];
    DWORD n;
    while (WinHttpReadData(request.value, buffer, sizeof(buffer), &n)) {
        if (!n) return true;
        if (bytes.size() + n > limit) return false;
        bytes.insert(bytes.end(), buffer, buffer + n);
    }
    return false;
}
#else
static size_t append_bytes(char *data, size_t size, size_t count, void *context)
{
    auto& bytes = *static_cast<std::vector<char>*>(context);
    size_t n = size * count;
    if (bytes.size() + n > limit) return 0;
    bytes.insert(bytes.end(), data, data + n);
    return n;
}

bool download_crop(const std::string& url, std::vector<char>& bytes)
{
    CURL *handle = curl_easy_init();
    if (!handle) return false;
    curl_easy_setopt(handle, CURLOPT_URL, url.c_str());
    curl_easy_setopt(handle, CURLOPT_USERAGENT, "ShandalarSDL/1.0");
    curl_easy_setopt(handle, CURLOPT_TIMEOUT, 20L);
    curl_easy_setopt(handle, CURLOPT_NOSIGNAL, 1L);
    curl_easy_setopt(handle, CURLOPT_FAILONERROR, 1L);
    curl_easy_setopt(handle, CURLOPT_WRITEFUNCTION, append_bytes);
    curl_easy_setopt(handle, CURLOPT_WRITEDATA, &bytes);
    bool ok = curl_easy_perform(handle) == CURLE_OK;
    curl_easy_cleanup(handle);
    return ok;
}
#endif
