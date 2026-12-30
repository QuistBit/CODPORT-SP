#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <Windows.h>
#include "../sample/codport_session_limit.h"
#include "../sample/codport_session_limit_env.h"
#include <filesystem>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

static constexpr unsigned sentinel = 0xA5A5A5A5U;
static constexpr int defaultSentinel = -313;
static constexpr wchar_t envName[] = L"CODPORT_RDP_SESSION_SECONDS";
struct Result { std::string name; bool pass; int accepted; unsigned seconds; int usedDefault; DWORD apiLength; DWORD apiError; };
struct Case { const char* name; std::wstring text; bool valid; unsigned expected; };
static std::vector<Result> results;
static unsigned exhaustiveCases = 0, exhaustiveFailures = 0;
static void ParseCase(const char* name, const wchar_t* text, size_t length, bool valid, unsigned expected) {
    unsigned seconds = sentinel;
    const int accepted = codport_parse_session_limit(text, length, &seconds);
    const bool pass = accepted == (valid ? 1 : 0) && seconds == (valid ? expected : sentinel);
    results.push_back({name, pass, accepted, seconds, defaultSentinel, 0, 0});
}
static void EnvCase(const char* name, const wchar_t* text, bool valid, unsigned expected, int expectedDefault) {
    unsigned seconds = sentinel; int usedDefault = defaultSentinel;
    const BOOL set = SetEnvironmentVariableW(envName, text);
    wchar_t raw[8]{}; SetLastError(ERROR_SUCCESS);
    const DWORD length = GetEnvironmentVariableW(envName, raw, 8), error = GetLastError();
    const int accepted = codport_read_session_limit(&seconds, &usedDefault);
    const bool pass = set && accepted == (valid ? 1 : 0) && seconds == (valid ? expected : sentinel)
        && (!valid || usedDefault == expectedDefault);
    results.push_back({name, pass, accepted, seconds, usedDefault, length, error});
}
static void WriteJSON(std::ostream& out, const char* emptySemantics, bool restored, ULONGLONG elapsed) {
    unsigned failed = exhaustiveFailures;
    for (const auto& r : results) if (!r.pass) ++failed;
    out << "{\"harness\":\"standalone_native_session_limit_parser_and_environment\",\"status\":\""
        << (failed == 0 && restored ? "PASS" : "FAIL") << "\",\"failures\":" << failed
        << ",\"elapsed_ms\":" << elapsed << ",\"empty_set_environment_semantics\":\"" << emptySemantics
        << "\",\"environment_restored\":" << (restored ? "true" : "false")
        << ",\"environment_mutations_process_local\":true,\"rdp_game_auth_network_calls\":false,"
        << "\"exhaustive_canonical_0_through_9999\":{\"cases\":" << exhaustiveCases
        << ",\"failures\":" << exhaustiveFailures << "},\"cases\":[";
    for (size_t i = 0; i < results.size(); ++i) {
        if (i) out << ',';
        const auto& r = results[i];
        out << "{\"name\":\"" << r.name << "\",\"pass\":" << (r.pass ? "true" : "false")
            << ",\"accepted\":" << r.accepted << ",\"seconds\":" << r.seconds
            << ",\"used_default\":" << r.usedDefault << ",\"api_length\":" << r.apiLength
            << ",\"api_error\":" << r.apiError << '}';
    }
    out << "]}\n";
}
int wmain(int argc, wchar_t** argv) {
    if (argc != 3 || std::wstring(argv[1]) != L"--out") return 2;
    const std::filesystem::path output(argv[2]);
    if (!output.is_absolute() || !std::filesystem::is_directory(output.parent_path())) return 2;
    HANDLE reserve = CreateFileW(output.c_str(), GENERIC_WRITE, 0, nullptr, CREATE_NEW, FILE_ATTRIBUTE_NORMAL, nullptr);
    if (reserve == INVALID_HANDLE_VALUE) return 2;
    CloseHandle(reserve);
    const ULONGLONG started = GetTickCount64();
    SetLastError(ERROR_SUCCESS);
    const DWORD originalLength = GetEnvironmentVariableW(envName, nullptr, 0), originalError = GetLastError();
    const bool originalAbsent = originalLength == 0 && originalError == ERROR_ENVVAR_NOT_FOUND;
    const bool originalEmpty = originalLength == 0 && originalError == ERROR_SUCCESS;
    std::wstring original;
    if (originalLength) {
        std::vector<wchar_t> copy(originalLength);
        const DWORD read = GetEnvironmentVariableW(envName, copy.data(), originalLength);
        if (read >= originalLength) return 2;
        original.assign(copy.data(), read);
    } else if (!originalAbsent && !originalEmpty) return 2;

    const std::vector<Case> cases = {
        {"minimum",L"60",true,60}, {"minimum_plus_one",L"61",true,61}, {"default_explicit",L"180",true,180},
        {"maximum_minus_one",L"7199",true,7199}, {"maximum",L"7200",true,7200},
        {"empty",L"",false,0}, {"zero",L"0",false,0}, {"below_minimum",L"59",false,0},
        {"above_maximum",L"7201",false,0}, {"leading_zero_minimum",L"060",false,0},
        {"leading_zero_default",L"0180",false,0}, {"all_zero",L"0000",false,0},
        {"plus",L"+60",false,0}, {"minus",L"-60",false,0}, {"leading_space",L" 60",false,0},
        {"trailing_space",L"60 ",false,0}, {"leading_tab",L"\t60",false,0}, {"trailing_tab",L"60\t",false,0},
        {"line_feed",L"60\n",false,0}, {"carriage_return",L"60\r",false,0}, {"vertical_tab",L"60\v",false,0},
        {"form_feed",L"60\f",false,0}, {"decimal_point",L"60.0",false,0}, {"exponent",L"6e1",false,0},
        {"hexadecimal",L"0x3c",false,0}, {"junk_suffix",L"60x",false,0}, {"junk_prefix",L"x60",false,0},
        {"internal_space",L"6 0",false,0}, {"large_four_digit",L"9999",false,0},
        {"five_digits",L"10000",false,0}, {"huge",std::wstring(4096,L'9'),false,0},
        {"fullwidth_digits",L"\xFF16\xFF10",false,0}, {"arabic_indic_digits",L"\x0666\x0660",false,0},
        {"mixed_unicode_digit",L"6\xFF10",false,0}, {"nonbreaking_space",L"\x00A0" L"60",false,0},
        {"surrogate",L"6\xD800",false,0}, {"zero_width_space",L"60\x200B",false,0}
    };
    ParseCase("absent_default",nullptr,0,true,180);
    ParseCase("null_nonzero_length",nullptr,1,false,0);
    for (const auto& c : cases) ParseCase(c.name,c.text.data(),c.text.size(),c.valid,c.expected);
    const wchar_t embedded[] = {L'6',L'\0',L'0'};
    ParseCase("embedded_nul",embedded,3,false,0);
    const wchar_t unterminated[] = {L'6',L'0'};
    ParseCase("explicit_length_unterminated_valid",unterminated,2,true,60);
    unsigned seconds = sentinel;
    results.push_back({"parser_null_output",codport_parse_session_limit(L"60",2,nullptr)==0,0,sentinel,defaultSentinel,0,0});
    for (unsigned i=0; i<=9999; ++i) {
        const std::wstring text=std::to_wstring(i); seconds=sentinel;
        const int accepted=codport_parse_session_limit(text.data(),text.size(),&seconds);
        const bool valid=i>=60 && i<=7200;
        if (accepted!=(valid?1:0) || seconds!=(valid?i:sentinel)) ++exhaustiveFailures;
        ++exhaustiveCases;
    }
    EnvCase("env_absent_default",nullptr,true,180,1);
    for (const auto& c : cases) {
        if (c.text.empty()) continue;
        const std::string name="env_"+std::string(c.name);
        EnvCase(name.c_str(),c.text.c_str(),c.valid,c.expected,0);
    }
    const BOOL emptySet=SetEnvironmentVariableW(envName,L"");
    wchar_t raw[8]{}; SetLastError(ERROR_SUCCESS);
    const DWORD emptyLength=GetEnvironmentVariableW(envName,raw,8), emptyError=GetLastError();
    const bool observedPresentEmpty=emptyLength==0 && emptyError==ERROR_SUCCESS;
    const bool observedAbsent=emptyLength==0 && emptyError==ERROR_ENVVAR_NOT_FOUND;
    seconds=sentinel; int usedDefault=defaultSentinel;
    const int emptyAccepted=codport_read_session_limit(&seconds,&usedDefault);
    const bool emptyPass=emptySet && ((observedPresentEmpty && emptyAccepted==0 && seconds==sentinel)
        || (observedAbsent && emptyAccepted==1 && seconds==180 && usedDefault==1));
    results.push_back({"env_actual_empty_set",emptyPass,emptyAccepted,seconds,usedDefault,emptyLength,emptyError});
    const char* semantics=observedPresentEmpty?"present_empty":observedAbsent?"absent_after_empty_set":"unexpected";
    seconds=sentinel; usedDefault=defaultSentinel;
    const bool nullSeconds=codport_read_session_limit(nullptr,&usedDefault)==0 && usedDefault==defaultSentinel;
    const bool nullDefault=codport_read_session_limit(&seconds,nullptr)==0 && seconds==sentinel;
    results.push_back({"env_null_seconds",nullSeconds,0,sentinel,usedDefault,0,0});
    results.push_back({"env_null_used_default",nullDefault,0,seconds,defaultSentinel,0,0});
    const bool restored=SetEnvironmentVariableW(envName,originalAbsent?nullptr:original.c_str())!=FALSE;
    std::ofstream file(output,std::ios::trunc);
    WriteJSON(file,semantics,restored,GetTickCount64()-started); file.close();
    if (!file) return 3;
    unsigned failures=exhaustiveFailures; for (const auto& r:results) if (!r.pass) ++failures;
    std::cout << "cases=" << results.size() << " exhaustive=" << exhaustiveCases << " failures=" << failures
        << " empty_semantics=" << semantics << " restored=" << restored << '\n';
    return failures==0 && restored ? 0 : 1;
}
