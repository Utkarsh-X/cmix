#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "ppmd_page.h"

// Minimal stub for msg_note used by ppmd_page.cpp
void msg_note(int code) {
  fprintf(stderr, "msg_note(%d)\n", code);
}

static uint64_t pattern_for(uint64_t page_idx, uint64_t off) {
  return (page_idx * 0x9E3779B97F4A7C15ULL) ^ (off * 0xBF58476D1CE4E5B9ULL) ^ 0xA5A55A5A12345678ULL;
}

int main() {
  const char* backing = "/tmp/test_ppmd_option3_resize.page";
  remove(backing);

  // 1. Initialize with 512 MiB canonical heap, 64 MiB initial pool (Option 3)
  const unsigned long long heap_bytes = 512ULL * 1024ULL * 1024ULL;
  const unsigned long long init_puf   = 64ULL  * 1024ULL * 1024ULL;
  ppmd_page::hilfs = 1;  // match -c/-d helper mode
  int rc = ppmd_page::start(heap_bytes, init_puf, backing);
  assert(rc == 0);
  assert(ppmd_page::V.rahmen == 16384ULL);  // 64 MiB = 16,384 * 4 KiB
  printf("INIT_OK: rahmen=%llu (64 MiB), hilfs=%d\n", ppmd_page::V.rahmen, ppmd_page::hilfs);

  // 2. Touch 42,000 pages (> 40,962 misses) and write deterministic 64-bit tags
  //    to force dirty-frame evictions and qualify ber_kib >= 160 MiB.
  const uint64_t num_pages = 42000ULL;
  unsigned char* base = ppmd_page::V.heap;
  for (uint64_t p = 0; p < num_pages; ++p) {
    unsigned char* addr = base + (p << 12) + 64;
    uint64_t val = pattern_for(p, 64);
    unsigned char* dst = ppmd_page::xl_w(addr, sizeof(val));
    memcpy(dst, &val, sizeof(val));
    // Also test a page-spanning write at page boundary every 1000 pages
    if (p > 0 && (p % 1000 == 0) && p + 1 < num_pages) {
      unsigned char* cross = base + (p << 12) + 4092;
      uint64_t cval = pattern_for(p, 4092);
      unsigned char* cdst = ppmd_page::xl_w(cross, sizeof(cval));
      memcpy(cdst, &cval, sizeof(cval));
    }
  }
  printf("WRITE_OK: pages=%llu fehlgriff=%llu rueckschreibung=%llu\n",
         (unsigned long long)num_pages, ppmd_page::V.fehlgriff, ppmd_page::V.rueckschreibung);
  assert(ppmd_page::V.fehlgriff >= 40962ULL);

  // 3. Drive dyn_tick() across DYN_HALTE (8,388,608 model bytes) to trigger real dyn_setze()
  //    Note: with fehlgriff=42000 (~164 MiB), pool can grow 64 -> 128 MiB.
  for (uint64_t t = 0; t < DYN_HALTE + 512ULL; ++t) {
    ppmd_page::dyn_tick();
  }
  printf("AFTER_STEP1: rahmen=%llu (%llu MiB) wechsel=%llu wachs=%llu\n",
         ppmd_page::V.rahmen, (ppmd_page::V.rahmen * 4096ULL) >> 20,
         ppmd_page::V.dyn_wechsel, ppmd_page::V.dyn_wachs);
  assert(ppmd_page::V.rahmen == 32768ULL);  // 128 MiB
  assert(ppmd_page::V.dyn_wechsel >= 1);

  // 4. Touch 90,000 pages (> 65,536 + 8,192 misses) and drive dyn_tick() again:
  //    should grow up to 256 MiB (65,536 frames) and NEVER exceed 256 MiB!
  const uint64_t num_pages2 = 90000ULL;
  for (uint64_t p = num_pages; p < num_pages2; ++p) {
    unsigned char* addr = base + (p << 12) + 64;
    uint64_t val = pattern_for(p, 64);
    unsigned char* dst = ppmd_page::xl_w(addr, sizeof(val));
    memcpy(dst, &val, sizeof(val));
  }
  for (uint64_t t = 0; t < DYN_HALTE + 512ULL; ++t) {
    ppmd_page::dyn_tick();
  }
  printf("AFTER_STEP2: rahmen=%llu (%llu MiB) wechsel=%llu max_rahmen=%llu\n",
         ppmd_page::V.rahmen, (ppmd_page::V.rahmen * 4096ULL) >> 20,
         ppmd_page::V.dyn_wechsel, ppmd_page::V.dyn_max_rahmen);
  assert(ppmd_page::V.rahmen == 65536ULL);  // 256 MiB cap!

  // Drive another DYN_HALTE cycle: must NOT exceed 256 MiB
  for (uint64_t t = 0; t < DYN_HALTE + 512ULL; ++t) {
    ppmd_page::dyn_tick();
  }
  assert(ppmd_page::V.rahmen == 65536ULL);
  printf("CAP_256MIB_ENFORCED: rahmen=%llu\n", ppmd_page::V.rahmen);

  // 5. Verify ALL 90,000 pages (and page-spanning writes) read back bit-exact!
  for (uint64_t p = 0; p < num_pages2; ++p) {
    unsigned char* addr = base + (p << 12) + 64;
    uint64_t got = 0;
    const unsigned char* src = ppmd_page::xl_a(addr, sizeof(got));
    memcpy(&got, src, sizeof(got));
    assert(got == pattern_for(p, 64));
    if (p > 0 && p < num_pages && (p % 1000 == 0) && p + 1 < num_pages) {
      unsigned char* cross = base + (p << 12) + 4092;
      uint64_t cgot = 0;
      const unsigned char* csrc = ppmd_page::xl_a(cross, sizeof(cgot));
      memcpy(&cgot, csrc, sizeof(cgot));
      assert(cgot == pattern_for(p, 4092));
    }
  }
  printf("INTEGRITY_OK: all %llu pages + cross-boundary writes bit-identical after resizes.\n", (unsigned long long)num_pages2);

  // 6. Test overshoot edge case: inject fremd_kib > 6.1875 GiB via dyn_vorab_kib
  ppmd_page::V.dyn_vorab_kib = 6500000ULL;
  ppmd_page::V.dyn_rest = 1;
  ppmd_page::dyn_tick();
  ppmd_page::V.dyn_vorab_kib = 0;
  printf("OVERSHOOT_FLOOR_OK: rahmen=%llu (%llu MiB) schrumpf=%llu pendel=%llu\n",
         ppmd_page::V.rahmen, (ppmd_page::V.rahmen * 4096ULL) >> 20,
         ppmd_page::V.dyn_schrumpf, ppmd_page::V.dyn_pendel);
  assert(ppmd_page::V.rahmen == 16384ULL);  // floored at n_min = 64 MiB
  assert(ppmd_page::V.dyn_pendel == 0);

  ppmd_page::schluss();
  remove(backing);
  printf("PHASE_D_RESIZE_TEST_PASS\n");
  return 0;
}
