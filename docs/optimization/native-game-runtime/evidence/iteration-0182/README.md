# E0184 / iteration0182: original integrated software reverb

Research-only bounded original-component qualification. Parent df7f8a9; active GAME/source, user E0138 and OFF candidate acf9f5f remain unchanged. No new proposal patch or shared ABI.

The original room DSP is inside the pinned local MSS32 DLL: one shared digital driver ring, four comb and two allpass delay lines plus damping. The optional mssdsp.flt RIB filter chain is a separate consumer; this is not evidence that the campaign never uses plugins. Room table contents, original instructions, binaries and disassembly remain private.

Actual sample/master/room/stream setters, initialization, coefficient generation and DSP execute from the normal loaded DLL, retaining its original CRT math. Only timer/allocation/profiling and outer caller/input leaves are authored. Sample volume stores original pow(volume,double5/3); pan uses double(float.3). Software dry/wet Q11 coefficients are linear, and mono wet is unpanned. This is separate from native3D EAX3 log-mB conversion. Room setter order is reverb parameters FIRST, master wet SECOND: prior master wet affects predelay reposition. Tail deadline includes100ms and unsigned equality. Room changes retain/update histories in place.

288 DSP cases across12 x87 control words, two rates, mono/stereo,64/127frames and three room sequences pass twice with distinct allocations. Output digests/final numeric state match; guards, wrap, tail expiry and in-place room transitions pass. Additionally2304sample/2304stream/576master/624room/6912gain/300volume-pan/9tail cases pass. The1000ms max buffer preference is authored, not an established original default.

[Exact offsets, original range hashes, law, observer leaves and limits](SOFTWARE_REVERB_CONTRACT.json). [Compiler/input/source hashes, commands and process CPU/wall/memory](validation-summary.json). One final functional run; no comparable control/candidate speed measurement. Original DLL/ASM is not ASan/UBSan.

Reproduce on Windows x86 from an MSVC14.52 x86 Native Tools environment, with the local legally installed original DLL and existing iteration0181 proposal:

    python docs/optimization/native-game-runtime/evidence/iteration-0182/run_mss_software.py --proposal-root build/native-game-runtime/iteration-0181/proposal --mss "C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/mss32.dll" --build-dir build/native-game-runtime/e0184-reproduction

The build directory must be new. The fixture loads no GAME or audio device. Input is authored already mixed post-send int32 impulse/zeros, not decoded/resampled original sources. Whole mixer/resampler/final16-bit PCM, stream lifecycle, device/thread timing and campaign remain unqualified. Shared-tail lifetime implications are architectural inference, not a tested map-reset protocol.

The old software-final C compile/run passed; its Python runner wrongly required PASS at the first line after adding a VOLUME diagnostic. That runner assertion was corrected and the final software-verified run passed. No production change was rejected or hidden.

Existing E0183 modules/build/ABI/component receipts are reused after exact active/proposal/source/module hash checks; unchanged suites are not rerun. No new full Training, FPS/server-tick/performance claim or user-build delivery.

The user's attached log was rechecked: identical SHA3040f487…6b885 to iteration0135; the3800 facial failure was fixed by accepted905ad91/E0138, but the log has no loaded DLL identity. [Recheck and Proton/Linux hash command](user-log-recheck.json). This does not establish that the user loaded the wrong DLL or validate the actual fixed call.

Next: C2B4C2E4C4B: implement the restored shared MSS-style software2D bus together with a real current source/send and PCM consumer. Reuse E0184 builtin DSP, raw setters/room ordering/tail, gamma5/3-pan.3/Q11 law and E0183 source/class/resource/clock/PCM leases. Resolve only the specific remaining raw/master/resampler/phase binding needed for actual connection; no unchanged setter/filter/getter/DSP probe series, EAX/gain substitution, queued command or per-actor decay state. Keep streams32..44/close and190/192/193loop separate until genuine owned producers/consumers exist. Preserve reset/delete/reuse/reentry/currentness and active server fix. Shared review patch only, HOLD/selectorOFF; active/user build unchanged.
