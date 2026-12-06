# รายงานผู้ตรวจอิสระ · V1 Phase 0 และ Phase 1 · รอบ P1-R1

คำตัดสินที่แนะนำ: **APPROVED WITH CONDITIONS** (เป็นข้อเสนอแนะเท่านั้น ไม่ใช่การอนุมัติ) · CRITICAL 0 · HIGH 0 · MEDIUM 3 · LOW 4 · INFORMATIONAL 7 · ไม่ใช่ G1 · ไม่เริ่ม Phase 2 · [ดัชนีรีวิว](../REVIEW_REPORT.md) · [สารบัญเอกสาร](../INDEX.md)

รายงานนี้ใช้ข้อมูลสังเคราะห์เท่านั้น ไม่มีราคาหรือปริมาณจากไฟล์จริง และไม่ได้เปิด `data/raw/`, `docs/DATA_QUALITY_REPORT.md` หรือ `docs/reviews/V1_PHASE_0_REVIEW_REPORT.md`

## 0. บันทึกการตรวจ

| รายการ | ค่า |
|---|---|
| วันที่ เวลา เขตเวลา | 2026-12-06 เริ่ม 22:49:21 และสิ้นสุดการทดสอบ 23:15:45 เวลา +07 (Asia/Bangkok) |
| ผู้ตรวจ | Claude (โมเดล Sonnet 5.5, `claude-sonnet-5-5`) ผ่าน Claude Code บนเครื่องของเจ้าของ ผู้ใช้ uid 501 ไม่ใช่ root |
| การเปิดเผยความเป็นอิสระ | ทั้ง 30 commit ของ Phase 0–1 มีบรรทัด `Co-Authored-By: Claude Fable 5.2` ผู้ตรวจเป็นโมเดลตระกูล Claude เดียวกัน คนละเซสชัน ไม่มีความจำของงานนั้น ไม่ได้เขียน แก้ หรือรับรองโค้ดที่ตรวจ แต่ไม่ใช่ผู้ตรวจที่แยกจากผู้ผลิตเด็ดขาด เจ้าของควรถ่วงน้ำหนักข้อนี้ และอาจขอผู้ตรวจคนละค่ายหรือมนุษย์ตรวจซ้ำก่อนใช้ข้อมูลจริง |
| branch และ HEAD | `master` · `598d1ea8ed79e672a399d237e0b2917cbe6641a7` ตรงกับ `origin/master` และ `ai/delegate-20261205-2346` ตามอ้างอิงในเครื่อง |
| `git status --short --branch --untracked-files=all` | ก่อน (22:49) และหลังการทดสอบ (23:15): `## master...origin/master` ไม่มีรายการอื่น ไฟล์ที่ถูกละเว้นซึ่งอ่านเฉพาะชื่อ path: `.ai/`, `data/raw/`, `docs/DATA_QUALITY_REPORT.md`, `docs/reviews/V1_PHASE_0_REVIEW_REPORT.md` หลังเขียนรายงานนี้ สถานะเปลี่ยนเฉพาะไฟล์ใน §9 |
| รุ่นที่ตรึง | ฐาน Phase 0 `a260764` · รุ่นโค้ดของหลักฐาน Z `3abd749` · รุ่นส่งมอบ `598d1ea` ความต่าง `3abd749..598d1ea` มีเฉพาะ `docs/` (10 ไฟล์), `README.md` และ `AGENTS.md` ไม่มี `src/`, `tests/`, `alembic/`, `.github/`, `pyproject.toml`, `uv.lock` เปลี่ยน โค้ดที่ทดสอบจึงเท่ากับโค้ดของหลักฐาน Z |
| สภาพแวดล้อมทดสอบ | `git archive HEAD` สองสำเนาในพื้นที่ชั่วคราว (เฉพาะไฟล์ที่ track 162 ไฟล์ ไม่มีไฟล์จำกัดสิทธิ์) CPython 3.13.9 · มี Git index ของไฟล์ที่อนุญาตเพื่อให้ `make secret-scan` ทำงาน |
| PostgreSQL | คลัสเตอร์ใหม่ 16.4 ที่ผู้ตรวจสร้างเอง (`initdb` จาก `/Library/PostgreSQL/16/bin`) data directory นอก repo ฟังที่ `127.0.0.1:54329` เจ้าของ process คือ `seal` (pid 78222) ตรวจ `data_directory` ผ่าน `SHOW` ก่อนตั้ง URL เซิร์ฟเวอร์เดิม (pid 552 เจ้าของ `postgres`) ไม่ถูกเชื่อมต่อ ตอนจบหยุดคลัสเตอร์และลบ data directory schema ที่ค้างจากสคริปต์ทดลองของผู้ตรวจ (`rb_*`) ถูกลบก่อนปิด ไม่พบ `ta_test_*` ค้างจากชุดเทสต์ของโครงการ และไม่มี client อื่นเชื่อมต่อ ผมไม่ได้ตรวจตารางใน schema `public` |
| สิ่งที่ไม่ได้ทำ | ไม่เปิดไฟล์จำกัดสิทธิ์ · ไม่แก้ production code หรือเทสต์เดิม · ไม่ stage/commit/push · ไม่ติดต่อ GitHub หรือผู้ให้บริการข้อมูลจริง · ไม่รัน `make ci` และ `pip-audit` (ต้องใช้เครือข่าย) · ไม่เปิดเครือข่าย |
| ที่เก็บหลักฐานดิบ | `/private/tmp/claude-501/s/515683250539/scratchpad/review/evidence/` (log) และ `.../lib/` (สคริปต์) นอกโครงการ ตามคำสั่ง ที่เก็บนี้อาจถูกล้างเมื่อรีบูต หากต้องการเก็บให้คัดลอกออก |

**ข้อจำกัดเรื่องการติดตั้ง.** `uv sync --frozen --offline` ล้มเหลวทั้งแบบมีและไม่มี extra `postgres` เพราะ cache ของ uv ไม่มี wheel ที่ตรงกับ lock (ผมไม่เปิดเครือข่ายเอง) ผมจึงสร้าง venv สองชุดโดยคัดลอกแพ็กเกจที่ล็อกไว้จาก `.venv` เดิมแล้วชี้ editable กลับมาที่สำเนา ตรวจแล้วรุ่นที่ติดตั้งตรง `uv.lock` ทุกตัว (58 pins ต่างจากที่ติดตั้งเพียง `colorama` ซึ่งใช้เฉพาะ Windows และชื่อเขียน `boolean.py`/`boolean-py` ต่างกัน) และ `uv lock --check --offline` ผ่าน การติดตั้งสะอาดสองครั้งตาม D15/TC-004a จึง **NOT VERIFIED** โดยผู้ตรวจ ดู P1R-007

## 1. คำตอบข้อ ก · งานที่ส่งมอบตรงกับ PLAN.md และข้อปรับแก้ที่อนุมัติหรือไม่

**สรุป.** ตรงกับ PLAN §§7–8 ในส่วนที่ Phase 1 ได้รับอนุญาตให้ทำ (เอนจินข้อมูลย้อนหลัง การนำเข้า CSV แบบออฟไลน์ ประวัติ revision แบบเพิ่มต่อท้าย การคำนวณสัปดาห์/เดือนตอนอ่าน สัญญา provider ที่มี CSV และ mock) ผมไม่พบความขัดกันระหว่างพฤติกรรมจริงกับ PLAN หรือกับ decision P1-D01–D23 ที่ทำให้ต้องตีกลับ ส่วนที่ขาดหรือพิสูจน์ไม่ได้เป็นข้อจำกัดที่บันทึกไว้แล้ว หรือเป็นช่องว่างด้านเอกสารและการใช้งาน

| สถานะ | รายการ |
|---|---|
| **ตรง** | Canonical schema 13 ฟิลด์ของ PLAN §7 อ่านได้ครบจาก daily query (รวมค่า null) · NULL volume ไม่ถูกเติม · K/M, %, คั่นหลักพัน, BOM, ไฟล์เรียงย้อนหลัง · OHLC ผิดถูกปฏิเสธ · ไม่ interpolate/ไม่สร้างแท่งที่หาย · ใบสรุป import มีทุกฟิลด์ที่ §7 กำหนด · import idempotent และเก็บประวัติแก้ไข A→B→A · week/month คำนวณจาก daily ด้วยขอบเขต session ที่ระบุ · ปฏิเสธ intraday จาก daily · แยก partial กับ final · provider interface `fetch_history/fetch_latest/health_check` มี CSV + mock · ไม่แทน spot ด้วย futures · CSV ใช้ได้โดยไม่ต้องมี API key |
| **ขาด (ภายในขอบเขตที่อนุมัติ)** | PLAN §8 ข้อ 3 (adapter ภายนอกที่ตรวจสอบแล้ว) · P01-T04.5/TC-010e **BLOCKED** ตาม D13 (เจ้าของสั่ง) · PLAN §22 `data sync` ใช้งานได้จริงจากคอนโซลไม่ได้ เพราะไม่มี adapter (คืน `PROVIDER_NOT_CONFIGURED`) |
| **ขาด (ไม่อยู่ในแผนที่อนุมัติแต่กระทบผู้ใช้)** | คำสั่งลงทะเบียน instrument/session profile/series · คำสั่งอ่านแท่ง 1D/1W/1M · เอกสาร prerequisite ใน README ดู P1R-001, -002, -003 |
| **ขัดกัน** | เอกสารสถานะการ push (PROGRESS/PHASE_1_SUMMARY/VERIFICATION) กับอ้างอิง Git ในเครื่อง ดู P1R-006 · ไฟล์ตัวอย่าง `data/samples/synthetic.csv` กับ CSV profile เดียวที่มี ดู P1R-004 |
| **พิสูจน์ไม่ได้ (โดยผู้ตรวจ)** | ติดตั้งสะอาดสองครั้ง · Python 3.12 ในเครื่อง · CI ระยะไกลของ `598d1ea` · `pip-audit` · TLS/wire logging ของ transport · หลักฐานปฐมภูมิของ D13 · ข้อมูลจริงและ P0-DATA-001/D02–D04 (C6) |

**Phase 0 (ทบทวนหลักฐานและเงื่อนไขเดิมโดยไม่เปลี่ยนคำอนุมัติ).** ดู §3

## 2. คำตอบข้อ ข · ผู้ใช้คนเดียวบนเครื่องส่วนตัว

**คำตอบสั้น.** ตัวเอนจินถูกต้องตามที่ผมตรวจอิสระ แต่ **ผู้ใช้ทำครบวงจรด้วยคำสั่งที่ติดตั้งมาอย่างเดียวไม่ได้** ต้องใช้ Python เพิ่มในสามจุด: (1) ลงทะเบียน profile ปฏิทิน instrument และ series (2) อ่านแท่ง 1D/1W/1M กลับ (3) `data sync` ต้องมี adapter ที่ฝังด้วย Python นอกจากนั้นผู้ใช้ต้องเขียนไฟล์สิทธิ์ JSON เองซึ่ง README ไม่ได้บอกรูปแบบ

| ขั้น | คอนโซลที่ติดตั้ง | ต้อง Python | ผลที่สังเกต |
|---|---|---|---|
| ติดตั้ง `uv sync --frozen` | ใช่ | ไม่ | ผมทำซ้ำไม่ได้แบบออฟไลน์ (P1R-007) |
| `db migrate` สองครั้ง | ใช่ | ไม่ | exit 0 ทั้งสองครั้ง `empty -> 0002` แล้ว `0002 -> 0002 (no change)` มี 7 ตารางแอป |
| ลงทะเบียน profile/instrument/series | **ไม่มีคำสั่ง** | **ต้อง** | `import` ก่อนลงทะเบียนได้ exit 2 `UNKNOWN_SYMBOL: No instrument matches the requested identifier` ไม่บอกทางแก้ README ไม่กล่าวถึง |
| เปิดใช้ instrument | ไม่มีคำสั่ง | ต้อง | instrument ใหม่เริ่มเป็น disabled ต้องเรียก `set_instrument_enabled` ไม่เช่นนั้น `INACTIVE_INSTRUMENT` |
| ไฟล์สิทธิ์ `.private/rights/grants.json` | เขียนมือ | ไม่ | README ไม่ระบุคีย์ JSON ค่าต้องเป็นตัวพิมพ์เล็ก (`import`, `local_file`) รูปแบบอยู่เฉพาะใน `domain/rights.py` และ DECISIONS P1-D04 |
| โฟลเดอร์ `.private` | `mkdir -p` | ไม่ | ถ้า umask 022 โฟลเดอร์เป็น 0755 ทุก import ได้ exit 4 `AUDIT_UNAVAILABLE` (P1R-003) ต้อง `chmod 700` |
| `data import --preview` / commit / retry | ใช่ | ไม่ | ทำงานตามสัญญา ดู §4.5 ปลายทาง pipe/redirect ต้องมี grant `local_file` (ไม่เช่นนั้น exit 3 `DESTINATION_NOT_GRANTED`) |
| อ่านแท่ง 1D/1W/1M | **ไม่มีคำสั่ง** | **ต้อง** | `data query`/`data show` ไม่มี (exit 2) คอนโซลสร้าง `GuardedMarketData` โดยไม่มี `PeriodQueryService` (`cli/data.py:172`) (P1R-002) |
| `data sync` | มีคำสั่ง | ต้องฝัง adapter | `PROVIDER_NOT_CONFIGURED` exit 4 ตามที่ README บอก |

**ตัวอย่างที่ทำซ้ำได้จากฐานว่างจนเห็นข้อมูลที่ใช้ได้** (ไฟล์ `/private/tmp/claude-501/s/515683250539/scratchpad/review/repro/empty_to_data.py` ผมรันผ่านแล้วในโฟลเดอร์ว่าง ใช้เฉพาะ service API สาธารณะ):

```text
$ python empty_to_data.py
receipt WITH_ISSUES generation 1 inserted 2
1D 2024-05-30 10 12 9 11 4 final
1D 2024-05-31 11 15 10 14 5 final
1W 2024-05-27 10 15 9 14 9 incomplete missing=3
1M 2024-05-01 10 15 9 14 9 incomplete missing=21
```

สคริปต์ทำตามลำดับ: `migrate_database` → `ProfileService.register_profile` → `RegistryService.register_instrument` + `set_instrument_enabled` + `register_series` → เขียน grants (โฟลเดอร์ 0700) → `GuardedMarketData.commit_import` → `daily`/`periods` สัปดาห์และเดือนแสดง `incomplete` ด้วยเหตุผลที่ถูกต้อง: ปฏิทินสาธิตเปิดวันจันทร์–ศุกร์ แต่มีข้อมูลเพียงพฤหัส–ศุกร์ ระบบจึงไม่เติมแท่งที่หาย ผลรวม OHLCV (10,15,9,14,9) ตรงกับที่คำนวณด้วยมือ

**ผลต่อผู้ใช้และเกณฑ์ที่เกี่ยวข้อง (ก่อนจัดระดับ).** รอบ A ล้มที่ขั้นลงทะเบียน (ข้อความและ exit code ข้างต้น) รอบ B สำเร็จทั้งหมดเมื่อเตรียม registry ผ่าน service API เกณฑ์ที่ใช้ตัดสิน: AC-004e (`db migrate` สองครั้ง) AC-007i (import ด้วย registry ที่สร้างผ่าน service API) AC-010f (sync กับ mock) และ Review gate ของ DEVELOPMENT_PLAN ที่ขอ "registry/profile configuration" เป็นหลักฐานโดยไม่ได้บังคับให้มีคำสั่ง ทุกข้อผ่านตามถ้อยคำ ข้อจำกัดนี้ถูกบันทึกเป็น Standing limit 7–8 และเจ้าของรับทราบแล้ว จึงไม่ถือเป็น Phase 1 ล้มเกณฑ์ แต่ README ไม่บอก prerequisite ซึ่งขัดกับ PLAN §22 ("Document actual supported commands") ในเชิงใช้งาน และเป็นเหตุผลที่ผมจัด P1R-001–003 เป็น **MEDIUM** ไม่ใช่ HIGH

## 3. ผลทบทวน Phase 0 (รักษาประวัติ G0)

G0 อนุมัติสำหรับ Phase 0 เท่านั้นเมื่อ 2026-12-05 ผมไม่เปลี่ยนแปลงคำอนุมัติ ประวัติ R1–R6 และคำตัดสิน `APPROVED WITH CONDITIONS` ใน [REVIEW_REPORT.md](../REVIEW_REPORT.md) คงเดิม

| การตรวจ | วิธี | ผล |
|---|---|---|
| TC-003 ลิงก์ | สคริปต์อ่านเอกสาร `.md` ที่ track ทุกไฟล์ | 414 ลิงก์ ไฟล์เสีย 0 · anchor ที่สคริปต์ผมแจ้ง 1 รายการ (`DATA_DICTIONARY.md#session_profiles`) เป็นความผิดของกฎ slug ของผมที่ตัด `_` GitHub เก็บ `_` และหัวข้อ `#### session_profiles` มีจริง จึงถือว่า 0 เสีย |
| TC-002 ผังเก้าแบบ | นับ ` ```mermaid ` | 9 ผัง (ARCHITECTURE 5, BACKTESTING 1, DATA_DICTIONARY 1, EXTENSIBILITY 1, FIBONACCI 1) |
| matrix | แยกแถวของ `REQUIREMENTS_TRACEABILITY.md` | 47 แถว TC-001–047 ต่อเนื่องไม่ซ้ำ AC เลขเดียวกับ TC ทุกแถว ทุก task อยู่ใน DEVELOPMENT_PLAN ไม่มี ID กำพร้า V2–V5 มีแถวของตัวเองและแยกเป็น roadmap |
| ตรวจ hash ของ brief | `sha256sum docs/PHASE_0_BRIEF.md` | `07efe63b…6660bd` ตรงกับที่ INDEX บันทึก |
| ตัวอย่างคำนวณของวิธีที่วางแผน (ตรวจแบบออกแบบเท่านั้น) | สคริปต์ใช้สูตรจาก PLAN §10 และนิยามใน ANALYSIS_METHODOLOGY | 25/25 ตรงด้วยมือ: Fibonacci สองทิศทาง (UP 100/150/120 และ DOWN 150/100/130 ทุกระดับตาม FIBONACCI_METHODOLOGY) · SMA/EMA/RSI/MACD/Stochastic/ROC/TR/ATR/ADX/Bollinger/rolling vol/volume SMA · คะแนนแนวโน้ม S=1,A=1,M=0,F=−1 → 40 BULLISH · pivot สามเวกเตอร์ · ZigZag สี่เวกเตอร์รวมกรณีขอบ `C ≤ high−d` · ตัวอย่าง denominator ของ backtest (50% และขอบเขต 40–60%) |
| เป้ากับจุดยกเลิกในแท่งเดียว | อ่าน DECISIONS D08 และ BACKTESTING | กำหนดเป็น AMBIGUOUS และไม่สมมติลำดับ ตรงกับ PLAN §14 (ยังเป็นเอกสารเท่านั้น ยังไม่มีโค้ด) |
| Snapshot ประวัติ/immutability | อ่านออกแบบ | ยังไม่ถึงเฟส (P03) ส่วน snapshot ของ P0-DATA-003 ยังเปิด |

**ไล่เงื่อนไข C1–C7.** C1–C5 ตามที่ R5/R6 ยืนยันที่ระดับออกแบบ และ Phase 1 ส่งมอบสิ่งที่ C3 ขอ (ตาราง 3 และ 7 ตามเกณฑ์ ตรวจ reflection แล้ว) C6 ถูกรักษา: ผมไม่พบเส้นทางที่ Phase 1 อ่านไฟล์จริง และตัวอย่างที่ส่งมอบใช้ข้อมูลสังเคราะห์ C7 ยังมีผล ดู §6

**ทวนรายการเฉพาะ.** P0-DATA-003: ส่วน schema 7 ตารางตรวจได้แล้วและตรง (§4.5 กรณี 6) ส่วน snapshot ยังเปิดจนถึง pre-P03 · P0-ARCH-001: ตาราง 3/7 ตรงกับขอบเขตที่แก้ (reflection ทั้งสองเอนจิน ไม่มี `aggregate_inputs`) · P0-SEC-002: ตรวจ `git check-ignore` เอง 20/20 path ที่ต้องถูกละเว้น และ 6/6 ที่ต้องไม่ถูกละเว้น · P0-REQ-004: ปิดแล้ว (D15 บันทึก CPython 3.13.9) · N9: ฟิลด์ hash ของ `definition_hash`/`profile_hash` และ whole-file rejection ตรงตามเอกสาร (P1-D01, D02, D06 และผลที่เห็นในคอนโซล: ไฟล์ header ผิดได้ receipt `REJECTED` ใช้ generation 1 รุ่น) · P0-DATA-001/D02–D04 และสิทธิ์/ปฏิทินข้อมูลจริง: **ยังเปิด** ไม่ตรวจเพราะ C6

## 4. ตารางหลักฐาน

คอลัมน์ "หลักฐาน": **เดิม** = ผลจากเอกสารของผู้จัดทำ · **เอกสาร** = ผมอ่านและตรวจเอง · **รันเอง** = ผมรันหรือเขียนทดสอบสังเคราะห์ที่คำนวณคำตอบล่วงหน้าเอง

### 4.1 คำสั่ง รุ่น exit code และจำนวน (รันเองทั้งหมด)

| คำสั่ง | รุ่น | exit | ผล |
|---|---|---|---|
| `env -u TRADING_ANALYSIS_TEST_POSTGRES_URL make check` | 598d1ea (สำเนา) | 0 | Ruff "All checks passed!" · format "97 files already formatted" · mypy "no issues found in 97 source files" · pytest 1299 passed, 362 skipped · secret scan สะอาด |
| (เหมือนกัน) สาเหตุที่ข้าม | | | ข้าม 362 ทั้งหมดด้วยเหตุผลเดียว `BLOCKED: no disposable PostgreSQL instance` (กรณีที่พารามิเตอร์เป็น PostgreSQL) |
| `env -u … make migration-check` | | 0 | 330 passed, 230 skipped, 1101 deselected |
| `env -u … pytest -q -rs tests/regression/test_phase1_offline_smoke.py` | | 0 | 1 passed |
| `env -u … make negative-control` | | 0 | ใส่เทสต์ล้มเหลว → "1 failed, 1299 passed, 362 skipped" และ "injected failure detected" เอาออกแล้วผ่าน "clean run passed" ไม่มีไฟล์ตกค้าง `.secrets.baseline` sha256 ไม่เปลี่ยน |
| (PostgreSQL 16.4 `127.0.0.1:54329`) `make check` | | 0 | 1661 passed, 0 skipped · Ruff/format/mypy เหมือนกัน |
| (PostgreSQL) `make migration-check` | | 0 | 560 passed, 1101 deselected |
| (PostgreSQL) `.venv/bin/python -m pytest -q -rs` | | 0 | 1661 passed, 0 skipped |
| `make ci` / `pip-audit` | | ไม่ได้รัน | ต้องใช้เครือข่าย **NOT VERIFIED** (แยกส่วนออฟไลน์ที่รันได้แล้วข้างบน) |
| `uv lock --check --offline` | | 0 | "Resolved 59 packages" lock สอดคล้อง `pyproject.toml` |

ตัวเลขตรงกับหลักฐาน Z ของผู้จัดทำทุกบรรทัด (1299/362, 330/230, 1661/0, 560) แต่ผมไม่ใช้ตัวเลขนั้นเป็นข้อสรุป ข้อสรุปมาจากการทดสอบอิสระใน §4.5

### 4.2 งานย่อย 24 งาน

| งาน | สถานะที่ประกาศ | ที่ผมตรวจ | สถานะ | หลักฐาน |
|---|---|---|---|---|
| P01-T01.1 | DONE | pins ตรง lock (57/58 ชื่อเท่ากัน ต่างเฉพาะ Windows-only) ติดตั้งสะอาดซ้ำไม่ได้ | NOT VERIFIED (บางส่วน) | รันเอง |
| T01.2 | DONE | `git check-ignore` 20/20 และ 6/6 | PASS | รันเอง |
| T01.3 | DONE | ค่าเริ่มต้นออฟไลน์ + 8 กรณีล้มเหลว (key ไม่รู้จัก, เปิด external ไม่มี key, limit 0/ใหญ่เกิน, scheme อื่น, path หลุด) ถูกปฏิเสธทุกกรณี | PASS | รันเอง |
| T01.4 | DONE | workflow + negative control ในเครื่อง | PASS (ในเครื่อง) / NOT VERIFIED (ระยะไกล) | รันเอง/เดิม |
| T01.5 | DONE | 3 ตารางที่ 0001, 7 ที่ 0002 (ไม่นับ `alembic_version`) ทั้งสองเอนจิน ตรง DATA_DICTIONARY | PASS | รันเอง |
| T01.6 | DONE | สอง feed ชื่อเดียวกัน → ambiguous; futures basis แยก; ไม่รู้จัก symbol; instrument ปิด | PASS | รันเอง |
| T01.7 | DONE | ปกติ/สั้น/ปิด/DST/ไม่มีอยู่จริง/กำกวม | PASS | รันเอง |
| T01.8 | DONE | `db migrate` สองครั้งผ่านคอนโซล | PASS | รันเอง |
| T02.1 | DONE | ตาราง rights และ audit log 50 กรณี | PASS | รันเอง |
| T02.2 | DONE | migration 0002, trigger append-only, FK | PASS | รันเอง |
| T02.3 | DONE | parser: BOM, CRLF, K/M, %, คั่นหลักพัน, จำกัดขนาด | PASS | รันเอง |
| T02.4 | DONE | validator แถว/วัน | PASS | รันเอง |
| T02.5 | DONE | finality: ก่อน/ตรง/หลังขอบ, capture, later-row | PASS | รันเอง |
| T02.6 | DONE | revision writer, ซ้ำ, A→B→A, สองผู้เขียน, ตกก่อน/หลัง commit | PASS | รันเอง |
| T02.7 | DONE | ใบรับ 8 แถว (4+3+1; 2+1+1) | PASS | รันเอง |
| T02.8 | DONE | query รายวัน 13 ฟิลด์ + prefix equivalence + mutation | PASS | รันเอง |
| T02.9 | DONE | คำสั่ง `data import` (registry ผ่าน Python) | PASS | รันเอง |
| T03.1 | DONE | week/month ตามมือ (10,15,9,14,9) revision/withdraw/ขอบปี | PASS | รันเอง |
| T04.1 | DONE | CSV adapter: history/latest/health | PASS | รันเอง |
| T04.2 | DONE | mock adapter | PASS | รันเอง |
| T04.3 | DONE | transport กับ scripted transport (ไม่ผ่านเครือข่าย/TLS) | PASS (จำกัด) / TLS NOT VERIFIED | รันเอง |
| T04.4 | DONE | บันทึก D13 สอดคล้องภายใน; ไม่ได้ตรวจกับแหล่งปฐมภูมิ | PASS (เอกสาร) / หลักฐานปฐมภูมิ NOT VERIFIED | เอกสาร |
| T04.5 | BLOCKED | ไม่มี adapter | BLOCKED | เอกสาร |
| T04.6 | DONE | `data sync` ผ่าน `main(..., providers=)` และคอนโซลไม่มี adapter | PASS | รันเอง |

### 4.3 คู่ TC/AC 36 คู่

อ่านตาราง: **S** = SQLite, **P** = SQLite+PostgreSQL ตามที่ผมรัน `pytest -k tc_<id>` ซ้ำ (ผลตรงกับ VERIFICATION_REPORT ทุกแถว ผมไม่รวมยอดข้ามแถว เพราะเทสต์หนึ่งชื่ออาจมีหลาย ID) "ทดสอบอิสระ" ชี้กรณีใน §4.5 ผลรวม exit code ทุกแถวเป็น 0 ยกเว้น TC-010d/010e ซึ่งเป็น 5 (ไม่มีเทสต์ที่เลือก)

| TC/AC | PLAN § · Requirement · Task | ไฟล์:บรรทัดหลัก | pytest S / P | ทดสอบอิสระ (รันเอง) | สถานะ |
|---|---|---|---|---|---|
| 004a | §4 · NFR-STACK-001 · T01.1 | `pyproject.toml`, `uv.lock` | 4 / 4 | pins vs lock, `uv lock --check` | NOT VERIFIED (ติดตั้งสะอาด×2, 3.12, remote) |
| 004b | §5, §23 · NFR-SEC-001 · T01.2 | `.gitignore` | 47 / 47 | check-ignore 20 + 6 | PASS |
| 004c | §4, §23 · NFR-STACK-001 · T01.3 | `core/settings.py:17` | 39 / 39 | 9 กรณี | PASS |
| 004d | §26 · NFR-QA-001 · T01.4 | `Makefile`, `scripts/ci_negative_control.sh` | 5 / 5 | `make negative-control` | PASS (ในเครื่อง) · remote NOT VERIFIED |
| 004e | §22 · NFR-STACK-001 · T01.8 | `cli/main.py:59`, `services/migrations.py` | 19+2s / 21 | Round A: migrate ×2 | PASS |
| 005a | §7, §8 · FR-DATA-001 · T01.6 | `services/registry.py:112` | 40+13s / 53 | case 3 (ambiguous, futures) | PASS |
| 005b | §7 · FR-DATA-001 · T01.7 | `domain/sessions.py:274` | 43+2s / 45 | case 3 (DST, สั้น, ปิด, ไม่มีจริง) | PASS |
| 006a | §15 · NFR-DB-001 · T01.5/T02.2 | `alembic/versions/0001,0002` | 9+6s / 15 | case 6a (3→7, dictionary diff 0) | PASS |
| 006b | §15 · NFR-DB-001 · T01.5/T02.2 | `database/types.py:189` | 321+224s / 545 | case 6b, 6c | PASS |
| 007a | §7 · FR-DATA-002 · T02.3 | `data/importers/csv_parser.py:197,227,265` | 32 / 32 | case 1b | PASS |
| 007b | §7, §23 · FR-DATA-002 · T02.3 | `csv_parser.py:311` | 36 / 36 | case 1b (11 ไฟล์อันตราย, ขอบ ±1, path) | PASS |
| 007c | §7 · FR-DATA-002 · T02.4 | `data/validators/rows.py:58` | 31 / 31 | case 1b (15 + 11 กรณี) | PASS |
| 007d | §7 · FR-DATA-002 · T02.4 | `rows.py:58` | 10+1s / 11 | case 1 (8 แถว: ขัดกัน, ซ้ำ) | PASS |
| 007e | §7 · FR-DATA-002 · T02.4 | `data/validators/sessions.py:62` | 24 / 24 | case 3 (วันหยุด, วันสั้น, วันที่หาย, late) | PASS |
| 007f | §7 · FR-DATA-003 · T02.5 | `domain/finality.py:117` | 24+1s / 25 | case 3 (S, E, B−1s, B, X>R) | PASS |
| 007g | §7 · FR-DATA-003 · T02.5 | `finality.py:167` | 25 / 25 | case 3b (later-row, ไม่มี refresh, แถวอนาคต) | PASS (SQLite) |
| 007h | §7 · FR-DATA-002 · T02.7 | `services/csv_import.py:78` | 11+9s / 20 | case 1 + คอนโซล | PASS · ข้อสังเกต P1R-012 |
| 007i | §22 · FR-DATA-002 · T02.9 | `cli/data.py:127` | 18+12s / 30 | คอนโซล (S1–S9) | PASS |
| 008a | §7 · FR-DATA-003 · T02.6 | `services/importing.py:295` | 23+3s / 26 | case 3 (ส่งช้า, attest ใหม่) | PASS |
| 008b | §7 · FR-DATA-003 · T02.6 | `domain/revisions.py:156` | 9+4s / 13 | case 2 (A→B→A, ไฟล์เก่า) | PASS |
| 008c | §7 · FR-DATA-003 · T02.6 | `revisions.py:156` | 37+2s / 39 | case 3b, 4, 5 (withdraw, reopen, restore) | PASS (SQLite สำหรับ restore) |
| 008d | §14 · FR-DATA-003 · T02.6 | `importing.py:204,274` | 13+13s / 26 | case 6b (8 ผู้เขียน, ตก 2 จุด) | PASS |
| 008e | §3, §24 · NFR-PIT-001 · T02.8 | `services/market_query.py:109` | 9+9s / 18 | case 4 (13 ฟิลด์, 11 T×2, mutation 11/11) | PASS |
| 009a | §7 · FR-DATA-004 · T03.1 | `domain/periods.py:110` | 12+2s / 14 | case 5 (หลายสิบค่าตามมือ) | PASS |
| 009b | §7 · FR-DATA-004 · T03.1 | `services/period_query.py:87` | 12+2s / 14 | case 3, 5, 5b (ขอบ, DST, ปี) | PASS |
| 009c | §7 · FR-DATA-004 · T03.1 | `period_query.py:87` | 4+3s / 7 | case 5 (revise, withdraw, pinned) | PASS |
| 009d | §15 · FR-DATA-004 · T03.1 | `period_query.py:87` | 3+3s / 6 | case 6b (346/142 การอ่านพร้อมกัน ไม่ปนรุ่น) | PASS |
| 010a | §8 · FR-DATA-005 · T04.1/T04.2 | `data/providers/base.py:63`, `mock_provider.py:45`, `csv_provider.py:88` | 17 / 17 | case 8 (contract) | PASS |
| 010b | §8 · FR-DATA-005 · T04.3 | `data/providers/transport.py:125` | 35 / 35 | case 8 (429, timeout, Retry-After, quota, cost) | PASS (scripted) · TLS NOT VERIFIED |
| 010c | §8 · FR-DATA-005 · T04.3 | `transport.py:290,295,322` | 7 / 7 | case 8 (response/log/secret) | PASS (scripted) · wiring P1R-011 |
| 010d | §8 · FR-DATA-005 · T04.4 | `docs/DATA_SOURCES.md:37` | exit 5 / 5 (ไม่มีเทสต์) | อ่านเอกสาร | PASS (เอกสาร) · หลักฐานปฐมภูมิ NOT VERIFIED |
| 010e | §8 · FR-DATA-005 · T04.5 | — | exit 5 / 5 | — | **BLOCKED** (D13) |
| 010f | §22 · FR-DATA-005 · T04.6 | `services/syncing.py:63`, `guarded.py:94` | 13+9s / 22 | case 8 + คอนโซล | PASS |
| 011a | §23 · NFR-RIGHTS-001 · T02.1/T02.9/T04.6 | `domain/rights.py:131`, `services/rights.py:65` | 184+38s / 222 | case 7, คอนโซล | PASS |
| 011b | §23 · NFR-RIGHTS-001 | `rights.py:74` | 50+5s / 55 | case 7 (revoke ก่อน commit) | PASS |
| 011c | §23 · NFR-RIGHTS-001 | `services/audit_log.py:25,49,66,88` | 163+7s / 170 | case 7 (6 โหมด log เสีย) + คอนโซล | PASS |

"s" ในคอลัมน์ pytest S หมายถึงจำนวนที่ข้าม ข้ามทั้งหมดเพราะไม่มี PostgreSQL ในการรันแบบ S การรัน P ข้ามเป็นศูนย์ ผมไม่นับ pytest ที่ไม่เลือกเทสต์ (exit 5) เป็น PASS: TC-010d ใช้เอกสาร TC-010e ลง BLOCKED

### 4.4 การเทียบ P1-D01–D23 กับการทำงานจริง

| ID | ผลที่ตรวจ | สถานะ |
|---|---|---|
| D01 series identity | สอง series ต่าง basis/provider แยกกัน lookup ว่างๆ กำกวม | PASS |
| D02 session profile | DST/ไม่มีอยู่จริง/กำกวม/ข้ามวัน (17:00→17:00) ตรงตามมือ; แก้ DB ตรงแล้ว hash ไม่ตรง → ปฏิเสธ | PASS |
| D03 retry กับ rights log | retry คืน receipt เดิม ไม่มีแถวใหม่ และบันทึก ALLOW ชุดใหม่ทุกครั้ง ตรงกับการตีความที่เจ้าของอนุมัติ (การยืนยันตัวการตีความเป็นของเจ้าของ) | PASS |
| D04 policy/grants | revoke, expire ณ ขอบพอดี, ambiguous, operation/destination ไม่ผ่าน, UNKNOWN เสมอปฏิเสธ | PASS |
| D05 log | 9 ฟิลด์พอดี, โหมด 0600/0700, ไม่มีชื่อ source/ราคา, ล้มเหลวเมื่อ symlink/ไม่ปลอดภัย/เขียนไม่ได้/hardlink/ปิด | PASS · usability P1R-003 |
| D06 constraints | FK/trigger/precision ทั้งสองเอนจิน | PASS |
| D07 append-only | UPDATE/DELETE/TRUNCATE ถูกปฏิเสธ marker ย้ายไม่ได้ | PASS · P1R-009 |
| D08 parser | ตาม case 1b | PASS |
| D09 validation order | `HIGH_BELOW_OPEN` ก่อน `HIGH_BELOW_LOW` ตามลำดับที่เอกสารกำหนด | PASS |
| D10 finality | ตาม case 3, 3b | PASS |
| D11 revision rules | `FINAL_VALUE_CONFLICT`, `PREDECESSOR_MISMATCH`, withdraw/reopen/restore | PASS |
| D12 write path | 8 ผู้เขียนพร้อมกัน generation 1..8 ไม่ซ้ำ | PASS |
| D13 marker/recovery | ตก commit ก่อน marker → มองไม่เห็น → recover 1 ครั้ง (1,0) | PASS |
| D14 import pipeline | ใบรับ 8 แถว; preview ไม่เขียน; stale preview ถูกปฏิเสธ | PASS · P1R-012 |
| D15 daily query | prefix equivalence 22 การเทียบ + mutation จับได้ทุกจุด | PASS |
| D16 guarded access | ตรวจสิทธิ์ก่อนโหลด, recheck ก่อน commit | PASS |
| D17 import command | คอนโซล S1–S9 | PASS |
| D18/D19 period | ตรง; as_of ก่อน/หลังแก้ ตรง; `knowledge_time` ถูก | PASS |
| D20 providers | contract, token ปลอม ถูกปฏิเสธ | PASS |
| D21 transport/hold | scripted เท่านั้น | PASS (จำกัด) |
| D22 sync | replay, `[start,end)`, ล้มเมื่อ provider ผิดชื่อ/ไม่มี symbol | PASS |
| D23 runner pin | ไฟล์ workflow ระบุ `ubuntu-24.04` ยังไม่เคยรันบน remote | NOT VERIFIED (remote) |

**ยืนยันตามที่ผู้จัดทำร้องขอ.** TC-007h: บรรทัด 2–5 เป็นปัญหาระดับแถว (`HIGH_BELOW_OPEN`, `CONFLICTING_KEY`×2, `ZERO_RANGE`) และคำเตือน `LATE_SESSION` สองรายการ (2024-03-08, 2024-03-11) ระดับไฟล์ **ตรงสัญญา** เมื่ออ่านว่า "Require issue locations 2,3,4 and 5" หมายถึงอย่างน้อยชุดนี้ แต่ผลขึ้นกับเวลารับไฟล์ ดู P1R-012

### 4.5 รอบ B: เหตุการณ์ 8 กรณี (ทดสอบอิสระ ค่าที่คาดคำนวณด้วยมือก่อน)

| กรณี | ทดสอบอะไร | ผลที่คาด → จริง | SQLite | PostgreSQL |
|---|---|---|---|---|
| 1 รูปแบบ/ไฟล์ | BOM, CRLF, Price/Close, คั่นหลักพัน, K/M, %, volume ว่าง/`-`/0, 15 + 11 การดัดแปลงเซลล์, 11 ไฟล์อันตราย, ขอบขนาด/แถว ±1, symlink/FIFO/dir/`..` | ทุกตัวถูก parse/ปฏิเสธด้วยกฎที่คาด; SHA-256 ตรงไบต์ (รวม BOM) | 9/9 | (parser ไม่ขึ้นกับเอนจิน) |
| 1+2 ใบรับ 8 แถว และซ้ำ | ถอดตารางจาก AC เอง ได้ไบต์เหมือนไฟล์ใน repo; original 8 = 4+3+1; 4 = 2+1+1; ช่วง D1–D4; issue 2,3,4,5 + LATE ×2; preview เขียน 0 แถว; commit ด้วย generation เก่าถูกปฏิเสธ; retry/ทับช่วง/A→B→A/ไฟล์เก่า/ปิดแล้วเปิดใหม่ | ตรงทุกค่า | 24/24 | 24/24 |
| 3 เวลา | ก่อน S / S / E / B−1s / B / X<B,R≫B / X=R=B / X>R; วันหยุด; วันสั้น; DST; วันที่หาย; ไม่เติมแท่ง; ไม่ใช้ futures | ตรง (ไฟล์เก็บก่อนปิดแล้วส่งช้า = PARTIAL; attest ใหม่ = FINAL rev2 ครั้งเดียว) | 29/29 | 29/29 |
| 3b | later-row witness, ไม่มี refresh guarantee, แถวอนาคต, withdraw → restore, predecessor ผิด | ตรง | 6/6 | ไม่ได้รัน (คลัสเตอร์ปิดแล้ว) |
| 4 prefix equivalence | ฐานตัดที่ T เทียบฐานเต็ม `as_of T` ที่ T 11 จุด × (completed, with partial) เทียบ 13 ฟิลด์ + revision ID + withdrawn + watermark; reopen เป็น PARTIAL; mutation กรองเฉพาะ session_date | เท่ากันทุกคู่; mutation จับได้ 11/11 | 26/26 | 26/26 |
| 5 week/month | (10,12,9,11,4)+(11,15,10,14,5) → (10,15,9,14,9) ทั้งสองช่วง พร้อม revision ID ตามลำดับ; high→16; ถอนวันที่สอง; pinned watermark; volume NULL; ไม่ครบ; ปี/เดือน (10,15,9,14,10), (10,13,9,12,3), (12,15,11,14,7); ปฏิเสธ 4H/1H/15M/1D; as_of | ตรงทุกค่า | 33/33 + 5/5 | 33/33 + 5/5 |
| 6 schema/ความสมบูรณ์ | 3 ตารางที่ 0001 และ 7 ที่ 0002 ทั้งฐานว่างและฐานที่มีข้อมูล; ไม่มี `aggregate_inputs`; ชนิด/PK/FK/unique/index ตรงกันสองเอนจิน และตรง DATA_DICTIONARY; Decimal 18+12 หลักไป–กลับ; ส่วนเกิน 13 หลักถูกปฏิเสธทั้งสองทาง; instant UTC; append-only; 8 ผู้เขียนพร้อมกัน; ตกก่อน commit/หลัง commit ก่อน marker; อ่านพร้อมกันไม่ปนรุ่น | ตรง (PG ใช้ `timestamptz`, `numeric(30,12)`, `jsonb`; SQLite เก็บ instant เป็น integer) | 6a: 6, 6b: 17, 6c: 5 | 6a รวม 12 (ทั้งสอง), 6b: 17, 6c: 5 |
| 7 สิทธิ์/audit | revoke ระหว่าง preview–commit, revoke ใน load ก่อน publish, revoke หลัง commit ก่อนแสดง, expire ณ ขอบ, ปลายทาง pipe ไม่ได้รับ grant, ปลายทางไม่รู้จัก, log ปิด/symlink/ไม่ปลอดภัย/เขียนไม่ได้/dir เป็นไฟล์/hardlink | การปฏิเสธมาก่อนการเข้าถึง; DENY ถูกบันทึกด้วย correlation เดิม; อ่านส่วนตัวใช้ได้เมื่อ log ล่ม; เขียน/ส่งออกหยุดที่ exit 4; DENY ที่บันทึกไม่ได้ → exit 4 ไม่ใช่ 3 | 50/50 | 50/50 |
| 8 provider/sync | `main(..., providers=)` กับ mock: สำเร็จ, replay, `[start,end)`, provider ล่ม exit 4, ไม่มี adapter exit 4, ชื่อไม่ตรง exit 2, symbol ไม่มี exit 2, ไม่มีสิทธิ์ exit 3; contract ของ mock/CSV; transport scripted: timeout×3 backoff, 429+Retry-After, 4xx ครั้งเดียว, ขอบ deadline, quota, cost cap, ปิดใช้, งบเริ่มต้น 0 = ปฏิเสธ, scheme/host/userinfo, body ผิด/ใหญ่/gzip, ซ่อนความลับ | ตรง | 49/49 | 49/49 |

**ข้อจำกัดของ mock.** ผลทั้งหมดไม่พิสูจน์ TLS ตัวตนของเซิร์ฟเวอร์ หรือบริการจริง ไม่มี wire logging ที่ตรวจได้

### 4.6 รอบคอนโซลจริง (README + `trading-analysis`)

ทำในโฟลเดอร์ใหม่ ฐาน SQLite ว่าง registry เตรียมผ่าน service API ใช้เวลาระบบจริงของเครื่อง (2026-12-06) และ stdout เป็น pipe/ไฟล์ (= `local_file`)

| ขั้น | exit | ผล |
|---|---|---|
| `import --preview` ก่อนมี grants | 3 | `UNAUTHORIZED: GRANT_MISSING` และ audit log ถูกสร้างเองโหมด `.private` 0700, ไฟล์ 0600 |
| grants ไม่มี `local_file` | 3 | `DESTINATION_NOT_GRANTED` ก่อนแสดงอะไร |
| เพิ่ม `local_file` → preview | 0 | `at generation 0`, `inserted=2` |
| commit ฐานแล้วซ้ำ | 0, 0 | ครั้งแรก `generation 1` ครั้งที่สอง `generation 1 (replay)` receipt เดิม |
| ไฟล์ 8 แถว preview แล้ว commit `--expected-generation 1` | 0, 0 | `original=8 valid=4 rejected=3 duplicates=1 inserted=2 updated=1 unchanged=1`, sha256 ตรง `shasum -a 256` |
| ไฟล์ header ผิด | 2 | พิมพ์ summary `REJECTED generation 3` ก่อน แล้ว `INVALID_INPUT: UNKNOWN_COLUMN` (ใช้ generation หนึ่งรุ่น ตาม D06) |
| `data/samples/synthetic.csv` (ที่ repo ส่งมอบ) | 0 | ทุกแถว `INVALID_DATE` valid=0 และ commit ก็ exit 0 ใช้ generation 4 (P1R-004) |
| grant ถูก revoke / หมดอายุ | 3 | `GRANT_REVOKED` / `GRANT_EXPIRED` |
| log เขียนไม่ได้: import / preview ทางpipe | 4 | `AUDIT_UNAVAILABLE`, stdout ว่าง |
| log เขียนไม่ได้: preview ผ่าน pty (terminal) | 0 | ทำงานต่อได้ (อ่านส่วนตัวไม่ต้องบันทึก) |
| `.private` สร้างด้วย `mkdir -p` (0755) แล้ว import | 4 | `AUDIT_UNAVAILABLE`, ตลาด 0 แถว หลัง `chmod 700` ผ่าน (P1R-003) |
| `data sync` | 4 | `PROVIDER_NOT_CONFIGURED`; `--start` หลัง `--end` → exit 2 |

## 5. ปัญหาที่พบ

ระดับพิจารณาจากผลกระทบ ข้อ "ข้อจำกัดที่อนุมัติไว้" และ "หลักฐานที่ยังขาด" แยกชัดจากข้อบกพร่อง

### MEDIUM

**P1R-001 · MEDIUM · ผู้ใช้เดินจากฐานว่างถึงการ import ครั้งแรกไม่ได้โดยเอกสาร** — ข้อจำกัดที่อนุมัติ (Standing limit 7) บวกช่องว่างเอกสาร
- ตำแหน่ง: `README.md:9–52`, `cli/main.py:35–52`, `services/registry.py:53,74,79`, `services/profiles.py:42`, `domain/rights.py` (รูปแบบ grants)
- ผลกระทบ: คอนโซลไม่มีคำสั่งสร้าง profile, instrument, series; instrument ใหม่ถูกปิด; ไฟล์สิทธิ์ JSON ไม่มีเอกสารผู้ใช้; ข้อความผิดพลาด (`UNKNOWN_SYMBOL`, `INACTIVE_INSTRUMENT`) ไม่บอกทางแก้
- หลักฐาน: รอบ A §2 (exit 2); `repro/empty_to_data.py` แสดง 6 ขั้นที่ต้องรู้
- ผลที่ควรได้: README ส่วน "First import" ที่ทำตามแล้วได้ใบรับจริง
- วิธีแก้: เพิ่มส่วน First import พร้อมโค้ดหรือคำสั่งลงทะเบียนและตัวอย่าง `grants.json`; หรือ owner สั่งเพิ่มคำสั่งลงทะเบียนในสไลซ์ที่ได้รับอนุญาต; เพิ่ม remedy คงที่ในข้อความผิดพลาด
- เทสต์ยืนยัน: เทสต์ regression ที่รันตัวอย่างใน README จากไดเรกทอรีว่าง
- ผู้รับผิดชอบ: ผู้จัดทำ (เอกสาร) · เจ้าของ (ตัดสินว่าจะเพิ่มคำสั่งหรือไม่) · กำหนด: ก่อนเจ้าของลงนามรับ Phase 1 (ส่วนเอกสาร) และก่อนใช้ข้อมูลจริง

**P1R-002 · MEDIUM · ไม่มีคำสั่งที่ติดตั้งมาสำหรับอ่านแท่ง 1D/1W/1M** — ข้อจำกัดที่ไม่ได้อยู่ในแผน Phase 1 แต่ขัดเป้าหมายของผู้ใช้
- ตำแหน่ง: `cli/main.py:35–52` (มีเฉพาะ `db migrate`, `data import`, `data sync`), `cli/data.py:172` (`GuardedMarketData` ไม่รับ `periods`), `services/guarded.py:123–145`
- ผลกระทบ: ผู้ใช้เห็นเฉพาะจำนวนแถวและช่วงในใบรับ ต้องเขียน Python เพื่ออ่านข้อมูล
- หลักฐาน: `data query`/`data show` → exit 2; ตัวอย่างอ่านด้วย service ใน §2
- ผลที่ควรได้: ทางอ่านที่ผ่าน rights เดียวกัน (`query` ที่ `local_session`/`local_file`) ทั้งสามช่วงเวลา พร้อม `--as-of`/`--watermark`
- วิธีแก้: เพิ่ม `data show` ที่เรียก `GuardedMarketData.daily/periods` ในเฟสที่เจ้าของอนุญาต หรือบันทึกตัวอย่าง Python ใน README จนกว่าจะถึง P05/P09
- เทสต์ยืนยัน: TC-041 (CLI เท่ากับ service ตรงๆ) ทั้ง exit code และ revision ID
- ผู้รับผิดชอบ: เจ้าของตัดสินขอบเขต · ผู้จัดทำ · กำหนด: ก่อนใช้ข้อมูลจริง/รับ V1 (ไม่ขวาง Phase 1)

**P1R-003 · MEDIUM · `.private` ที่สร้างด้วย umask ปกติทำให้ทุกการเขียนล้มด้วย exit 4 โดยไม่บอกสาเหตุ**
- ตำแหน่ง: `services/audit_log.py:49–63` (ตรวจ `st_mode & 0o077`), `README.md:44`
- ผลกระทบ: ผู้ใช้ที่ `mkdir -p .private/rights` ก่อน (ลำดับที่เป็นธรรมชาติ) ได้ `AUDIT_UNAVAILABLE: rights audit log unavailable` ทุกครั้ง; ระบบปลอดภัย (ไม่มีเขียนตลาด) แต่ข้อความไม่ช่วยให้แก้
- หลักฐาน: คอนโซล §4.6 (exit 4, 0 แถวตลาด; หลัง `chmod 700` ผ่าน) และ case 7 (PASS ทั้งสองลำดับ)
- ผลที่ควรได้: ข้อความ/เอกสารที่ระบุให้ตั้งโหมด 0700 โดยไม่เปิดเผยค่าลับ
- วิธีแก้: README ขั้นตอน `mkdir -m 700`; หรือรหัสผิดพลาดเฉพาะ (เช่น `AUDIT_PATH_NOT_PRIVATE`) ที่ยังเป็นข้อความคงที่; หรือให้แอปสร้างโฟลเดอร์สิทธิ์เอง
- เทสต์ยืนยัน: ทดสอบคอนโซลสร้างโฟลเดอร์ 0755 แล้วคาดข้อความที่ระบุขั้นแก้
- ผู้รับผิดชอบ: ผู้จัดทำ · กำหนด: ก่อนเจ้าของใช้งานจริงครั้งแรก

### LOW

**P1R-004 · LOW · ไฟล์ตัวอย่างใช้ไม่ได้กับ CSV profile เดียวที่มี และ import ที่ valid=0 ยัง exit 0**
- ตำแหน่ง: `data/samples/synthetic.csv` (วันที่ `2001-01-02`), `data/importers/csv_parser.py:117–133` (`%m/%d/%Y`), `README.md:49`
- ผลกระทบ: ผู้ใช้ที่ลองไฟล์ตัวอย่างได้ใบรับที่ทุกแถวถูกปฏิเสธ exit 0 และเสีย generation หนึ่งรุ่น (commit ทดสอบแล้ว: generation 4)
- วิธีแก้: ปรับตัวอย่างให้ตรง profile (หรือเพิ่ม profile ISO) และให้ import ที่ valid=0 คืน exit ไม่ใช่ 0 หรือเตือนชัด
- เทสต์ยืนยัน: import ไฟล์ตัวอย่างจากคอนโซลแล้ว `inserted>0`
- ผู้รับผิดชอบ: ผู้จัดทำ · ก่อน Phase 2

**P1R-005 · LOW · คำเตือน `LATE_SESSION` ท่วมใบรับ**
- ตำแหน่ง: `data/validators/sessions.py:50–58,102–120`, `cli/data.py:94–125`
- ผลกระทบ: ไฟล์ 2 แถวภายใต้ profile ที่ครอบคลุมถึง 2025-12-31 และนาฬิกา 2026-12-06 ได้ 476 บรรทัด (22 KB) และเก็บทุกบรรทัดใน `data_quality_issues` (append-only ลดไม่ได้) ฐานของรอบคอนโซลหลัง 4 ใบรับมี 957 แถว ในนั้น 950 แถวเป็น `LATE_SESSION`
- วิธีแก้: รวมเป็นช่วงเดียว หรือจำกัดจำนวนและรายงานยอดรวม
- เทสต์ยืนยัน: ไฟล์สั้นกับ profile ยาวต้องได้ issue ไม่เกิน N รายการ
- ผู้รับผิดชอบ: ผู้จัดทำ · ก่อนใช้ข้อมูลจริง

**P1R-006 · LOW · บันทึกสถานะ push และ CI ระยะไกลล้าสมัย/ขัดกับ Git ในเครื่อง**
- ตำแหน่ง: `docs/PROGRESS.md` (Standing limit 1, Git state), `docs/PHASE_1_SUMMARY.md` (Standing limit 1, "Implementation and review record"), `docs/PHASE_1_VERIFICATION_REPORT.md` ("Remote CI evidence")
- ผลกระทบ: เอกสารระบุว่า commit หลัง `b7b63b6` อยู่ในเครื่องเท่านั้นและ branch งานคือ `ai/delegate-20261205-2346` แต่ reflog ของ `origin/master` ในเครื่องแสดง `update by push` เมื่อ 2026-12-06 15:54 +0700 ถึง `598d1ea` และ `master`, `ai/delegate-…`, `origin/*` ชี้ที่เดียวกัน ผมไม่ได้อ่านผล CI ระยะไกลของ `598d1ea` (ไม่ได้รับอนุญาตให้ใช้ credentials) จึง **NOT VERIFIED** ส่วนรายการ "authorization ของ push เมื่อ 2026-12-05 ยังไม่บันทึก" ก็ยังเปิด
- วิธีแก้: ผู้จัดทำ/เจ้าของปรับบันทึกให้ตรง ผู้ที่ได้รับอนุญาตอ่านผล CI ของ `598d1ea` (3.12 และ 3.13.9) แล้วบันทึก โดยไม่ push เพื่อเรียก CI
- ผู้รับผิดชอบ: เจ้าของ · ก่อนลงนามรับ Phase 1

**P1R-013 · LOW · ประเมินใหม่ข้อสังเกตจากรีวิวรายสไลซ์ 10 ข้อ** — ไม่มีข้อใดสูงกว่า LOW

| ข้อสังเกต | ระดับใหม่ | เหตุผล |
|---|---|---|
| `evidence` ใบรับมี `version: 1` แต่มี `allow_zero_range` เพิ่ม | INFORMATIONAL | digest ของคำขอรวมค่านี้อยู่แล้ว ไม่กระทบการทำซ้ำ แต่ควรเพิ่ม version เมื่อสคีมาเปลี่ยน |
| `assert` เพื่อ narrowing | INFORMATIONAL | ค่าที่มั่นใจโดย `Candidate.__post_init__` |
| IMPORT ALLOW ถูกบันทึกแม้ output ถูกปฏิเสธ | INFORMATIONAL | บันทึกเกินดีกว่าขาด |
| `cli/data.py` import `_config` ส่วนตัว | INFORMATIONAL | ความสะอาดโค้ด |
| `_available_at` overflow ที่ datetime สูงสุด | INFORMATIONAL | ไม่มีทางเกิดกับข้อมูลจริง ถูกป้องกันเป็นส่วนใหญ่ |
| transport แปลงข้อยกเว้นไม่คาดคิดเป็น `PROVIDER_UNAVAILABLE` | LOW | ซ่อนบั๊กของ adapter ในอนาคต ควรบันทึกชนิดข้อยกเว้นแบบปลอดภัยเมื่อมี adapter |
| HTTP-date `Retry-After` ใช้เมื่อมี `Date` | LOW | ตกกลับเป็น backoff อย่างปลอดภัย |
| `PeriodQueryService` สร้าง `ProfileService` ด้วยนาฬิการะบบ | INFORMATIONAL | ใช้อ่านเท่านั้น ไม่กระทบค่าที่ได้ (ตรวจแล้วกับ `as_of` และ watermark) |
| sync argument error ไม่มีบรรทัด `error: invalid arguments` | INFORMATIONAL | exit 2 ถูกต้อง |
| sync สร้าง CSV import service ที่ไม่ใช้ และใช้ข้อความ `SCHEMA_NOT_READY` ของ import | INFORMATIONAL | ข้อความเท่านั้น |

### INFORMATIONAL

- **P1R-007 · หลักฐานที่ยังขาด** — ผมทำซ้ำการติดตั้งสะอาด×2 (TC-004a/D15) ไม่ได้แบบออฟไลน์ Python 3.12 ไม่ได้ทดสอบ CI ระยะไกล 3.13.9 ไม่เคยรัน `pip-audit` ไม่ได้รัน ผู้รับผิดชอบ: เจ้าของ (อนุญาตเครือข่ายหรือรัน remote CI) ก่อนรับ V1
- **P1R-008** — การ withdraw/restore ใช้ได้เฉพาะระดับ `BatchRequest(operation="ADMINISTRATIVE")` ของ writer ไม่มี service หรือคำสั่ง (การแก้ราคาผ่าน `--correction` มี) ผมทดสอบที่ระดับ writer ผ่าน
- **P1R-009** — trigger ครอบเฉพาะ 4 ตารางตลาด `series.generation` และ `session_profiles` ถูก `UPDATE` ตรงได้ (ระดับเจ้าของเครื่อง) profile ที่ถูกแก้ตรวจพบด้วย hash และ fail closed ทั้ง import และ period query การแยก role ถูกกำหนดไว้ที่ review ก่อน P05 (D07)
- **P1R-010** — คอนโซลใช้ `SYNTHETIC_DAILY_PROFILE` เท่านั้น ไม่มีตัวเลือก CSV profile รูปแบบไฟล์จริงต้องรอ D02–D04 และเป็นงานก่อน G1
- **P1R-011** — `BoundedTransport`, `TransportPolicy`, `check_identity`, `is_late` ไม่ถูกใช้นอก `transport.py` (ใช้ใน tests เท่านั้น) `SyncService` ใช้เพียง `PageGuard` และ `check_bars` เมื่อ adapter ถูกอนุมัติ (T04.5) ต้องเดินสาย "basis/symbol ผิด" และ "ข้อมูลล่าช้า" เข้ากับ sync และพิสูจน์ TLS/wire logging
- **P1R-012** — AC ของ TC-007h ไม่ตรึงเวลารับไฟล์ แต่ผลมี `LATE_SESSION` สองรายการที่ขึ้นกับวันที่นาฬิกา ควรเพิ่มในเกณฑ์ว่า "บวก LATE_SESSION สองรายการเมื่อนาฬิกาหลัง 2024-03-11" และตรึง instant
- **P1R-014** — บันทึก D13 สอดคล้องภายใน (11 หัวข้อ ต่อ 2 ผู้ให้บริการ MISSING/PRESENT ชัดเจน) ผมไม่ได้ตรวจกับหน้าแหล่งปฐมภูมิ (ห้ามติดต่อผู้ให้บริการ) และการตรวจเดิมเมื่อ 2026-12-05 ไม่มีสิทธิ์ใช้ key จึงยังไม่พิสูจน์ว่าแหล่งใดใช้ได้ ข้อที่เจ้าของต้องยืนยันก่อนเปิด TC-010e: ตัวตน spot/หน่วย/basis, OHLC รายวัน, เวลา cutoff/finality, ความลึกประวัติ, สิทธิ์เข้าถึงและ quota ของแผนที่ใช้, ราคาและเพดานค่าใช้จ่าย, สิทธิ์เก็บ/แสดง/สำรอง/ส่งออก/LLM/Telegram เป็นลายลักษณ์อักษร พร้อมหลักฐานปฐมภูมิลงวันที่

## 6. รายการค้าง แยกตามจุดที่ขวาง

**ขวางการรับ Phase 1 (ไม่มี CRITICAL/HIGH) — เงื่อนไขก่อนเจ้าของลงนาม**
1. เจ้าของบันทึกการตัดสินใจรับหรือสั่งแก้ P1R-001 ถึง P1R-003 (ขั้นต่ำ: ปรับ README เป็นเอกสารล้วน ไม่แตะโค้ด)
2. ปรับบันทึกที่ล้าสมัย P1R-006 และเจ้าของ (หรือผู้ที่เขาอนุญาต) อ่านผล CI ระยะไกลของ `598d1ea` โดยไม่ push
3. เจ้าของรับรู้รายการ NOT VERIFIED: ติดตั้งสะอาด×2, Python 3.12, CI ระยะไกล, pip-audit, TLS (P1R-007, -011)

**ก่อน Phase 2** (ต้องมีการอนุญาตแยกจากเจ้าของ และไม่ทำให้ผลทบทวนนี้เป็นการอนุญาต)
- C7: P0-QUANT-001–008, P0-TEST-001, P0-DOC-001 และส่วนที่ถึงกำหนดของ P0-BACKTEST-001 (ระยะทางเป้าหมายต่ำสุด) ต้องแก้และให้ผู้ตรวจอิสระทบทวนซ้ำ ผู้รับผิดชอบคือ quant lead และผู้ตรวจ (DECISIONS: "Quant lead and reviewer, P02–04") กฎที่ยังคลุมเครือ: เงื่อนไขของ trend component F เมื่อไม่มี setup, กติกาแทน anchor/สถานะ slot ว่าง, จุดเริ่มค้นหา ZigZag ตรงข้าม, fixture ตัวชี้วัดที่หยุดที่ seed, ขอบ scenario ที่จุดสูงสุด/ต่ำสุดและ horizon เดียวทุก timeframe, การไขว้ที่ศูนย์ (QUANT-006), กฎ STRONG และบทบาท ADX (QUANT-007), การสลับ pivot (QUANT-008) หลักฐานที่ต้องได้: เอกสารวิธีที่แก้ + เวกเตอร์ที่คำนวณอิสระ + ตัวกลายพันธุ์ (RSI ค่าเฉลี่ยเลื่อน, EMA-alpha Wilder, look-ahead) + รายงานทบทวนใหม่ ห้ามปิดรายการเพราะเทสต์ข้อมูล Phase 1 ผ่าน
- ทบทวน D07 ซ้ำตาม Review gate ของ Phase 1 และบันทึกการตัดสิน
- P1R-004 และ P1R-005 ควรแก้ก่อนเพิ่ม feature บนข้อมูลชุดแรก

**ก่อนใช้ข้อมูลจริง และก่อนรับ V1 ทั้งระบบ (G1)**
- สิทธิ์และปฏิทินข้อมูลจริง (P0-DATA-001/D02–D04, P0-DATA-004), CSV profile ของไฟล์จริง (P1R-010), แบบฝึก §25 กับไฟล์จริง
- D13 และ adapter ที่ผ่านการตรวจ (P1R-011, -014), TLS และ wire logging
- ทางลงทะเบียนและอ่านข้อมูลที่ไม่ต้องใช้ Python หรือคู่มือผู้ใช้ (P1R-001, -002, TC-046)
- CI ระยะไกลทั้ง 3.12 และ 3.13.9, pip-audit, ติดตั้งสะอาดซ้ำ (P1R-007)
- ผมไม่รับรองความแม่นยำของการเทรดหรือฟีเจอร์วิเคราะห์ที่ยังไม่ถึงเฟส (Phase 2 ขึ้นไปยังไม่ถูกสร้าง)

## 7. คำตัดสิน

**Phase 1: APPROVED WITH CONDITIONS** (คำแนะนำของผู้ตรวจ การอนุมัติเป็นของเจ้าของ และห้ามเรียกการตรวจนี้ว่า G1)

เหตุผล: ไม่มี CRITICAL หรือ HIGH และเกณฑ์บังคับ AC-004–011 ที่ตรวจได้ในขอบเขตสังเคราะห์ผ่านด้วยการทดสอบอิสระบน SQLite และ PostgreSQL 16.4 (ยกเว้น 3b ที่รันเฉพาะ SQLite) รวมถึงไม่พบการรั่วไหลของสิทธิ์ ข้อมูลซ้ำ การย้อนประวัติ หรือการปนรุ่นในการอ่าน เงื่อนไขในข้อ 1–3 ของ §6 ต้องบันทึกก่อนลงนาม ข้อที่ผมพิสูจน์ไม่ได้ (ติดตั้งสะอาด, CI ระยะไกล, TLS, หลักฐานปฐมภูมิของ D13, ข้อมูลจริง) ไม่ถูกนับเป็นผ่าน ผู้ตรวจไม่ได้ลงชื่ออนุมัติแทนเจ้าของ

## 8. ข้อความสรุปสำหรับเจ้าของหรือผู้จัดทำบันทึกใน PROGRESS.md

> ผู้ตรวจอิสระ (Claude Sonnet 5.5, ตระกูลเดียวกับผู้ร่วมเขียน ไม่ใช่ผู้เขียนโค้ด) ตรวจ `598d1ea` (โค้ดเท่ากับ `3abd749`) เมื่อ 2026-12-06 22:49–23:16 +07 บนสำเนา `git archive` ใช้ข้อมูลสังเคราะห์ ผลที่แนะนำ APPROVED WITH CONDITIONS · CRITICAL 0 / HIGH 0 / MEDIUM 3 / LOW 4 / INFORMATIONAL 7 · ทดสอบอิสระผ่านทุกกรณีบน SQLite และ PostgreSQL 16.4 · NOT VERIFIED: ติดตั้งสะอาด×2, Python 3.12, CI ระยะไกลของ `598d1ea`, pip-audit, TLS · BLOCKED: TC-010e (D13) · ผู้ใช้ทำครบวงจรด้วยคอนโซลอย่างเดียวไม่ได้ (ลงทะเบียนและอ่านแท่งต้องใช้ Python; README ไม่บอก prerequisite) · ไม่มีการอนุมัติจากผู้ตรวจ ต้องการการตัดสินของเจ้าของและการอนุญาต Phase 2 แยกต่างหาก

## 9. ไฟล์ที่เปลี่ยนโดยการตรวจนี้

เพิ่ม `docs/reviews/V1_PHASE_1_REVIEW_REPORT.md` (ไฟล์นี้) และแก้ `docs/REVIEW_REPORT.md` (เพิ่มแถวในตารางประวัติและหัวข้อสรุปรอบนี้ ไม่แก้ข้อความเดิม) ไม่ได้แก้ `docs/INDEX.md` — ควรเพิ่มลิงก์ที่นั่นเมื่อผู้จัดทำบันทึก ไม่มีไฟล์ถูก stage ไม่มี commit ไม่มี push

**ขั้นตอนถัดไปที่อนุญาต:** เจ้าของอ่านรายงาน ตัดสินเงื่อนไข §6 ข้อ 1–3 และบันทึกคำตัดสิน Phase 1 ใน `docs/PROGRESS.md` ผู้จัดทำจึงแก้ P1R-001/-003/-004/-005/-006 ที่เป็นเอกสารหรือที่เจ้าของอนุญาต Phase 2 ต้องได้รับการอนุญาตจากเจ้าของแยกต่างหากหลังเงื่อนไข C7 ครบ **หยุดรอเจ้าของ**

## 10. ภาคผนวก 2026-12-07 · ผล CI ระยะไกลที่อ่านแล้ว และคำตัดสินที่เจ้าของแจ้งในแชท

ข้อความใน §0–§9 ไม่ถูกแก้ ภาคผนวกนี้เพิ่มเฉพาะข้อเท็จจริงใหม่หลังรายงานส่งแล้ว คำแนะนำของผู้ตรวจยังเป็น **APPROVED WITH CONDITIONS** และผมไม่ได้ตรวจโค้ดหรือเอกสารที่เจ้าของสั่งแก้เพราะยังไม่มีใครแก้

**หลักฐาน CI ระยะไกล (อ่านอย่างเดียว เจ้าของอนุญาตในแชทวันที่ 2026-12-07)** ใช้ `gh run list` และ `gh run view` ไม่ push ไม่รันซ้ำ ไม่เปิดบันทึกขั้นตอน (logs)

| รายการ | ผลที่อ่านได้ |
|---|---|
| run 47668369495 · event push · branch `master` | headSha `598d1ea8ed79e672a399d237e0b2917cbe6641a7` · สร้าง 2026-12-06T15:40:35Z · จบ 15:43:31Z · conclusion `success` |
| job `checks (3.13.9)` และ `checks (3.12)` | ทุกสเต็ปเป็น `success` รวม `uv sync --frozen --extra postgres` และ `make ci` |
| run 47667259330 · branch `ai/delegate-20261205-2346` | commit เดียวกัน · `success` |
| `make ci` ใน Makefile บรรทัด 6 | `check migration-check audit` |

สิ่งที่หลักฐานนี้ยังไม่บอก: จำนวนเทสต์ที่ผ่านหรือข้ามในแต่ละ job และผลของ `pip-audit` รายบรรทัด (ผมอ่านเฉพาะ conclusion ของ job และสเต็ป) ส่วนการติดตั้งสะอาดสองครั้งบนเครื่องผู้ตรวจ TLS หลักฐานปฐมภูมิของ D13 และข้อมูลจริง ยัง NOT VERIFIED ตามเดิม

**ผลต่อรายการเดิม**
- P1R-006: ส่วน "ยังไม่มีใครอ่านผล CI ระยะไกลของ `598d1ea`" ปิดแล้วด้วยตารางข้างบน ส่วนบันทึกที่ล้าสมัย (PROGRESS, PHASE_1_SUMMARY, VERIFICATION ที่ยังว่า commit หลัง `b7b63b6` ไม่ถูก push) ยังเปิดจนกว่าผู้จัดทำบันทึกจะแก้
- P1R-007: Python 3.12, CI ระยะไกล, `pip-audit` (ใน `make ci`) และ `uv sync --frozen` บน runner สะอาดหนึ่งครั้ง มี conclusion `success` จากระยะไกลแล้ว แต่ผมไม่ได้ยืนยันเองในเครื่อง

**คำตัดสินที่เจ้าของแจ้งในแชทวันที่ 2026-12-07 (ยังไม่ถูกบันทึกใน `docs/PROGRESS.md` ผู้จัดทำบันทึกต้องบันทึกเอง)**

| เงื่อนไข §6 | คำตัดสินของเจ้าของ | สถานะ |
|---|---|---|
| 1 · P1R-001 ถึง -003 | สั่งแก้ทั้งโค้ดและเอกสาร | ยังไม่มีใครแก้ ดูหมายเหตุข้างล่าง |
| 2 · P1R-006 และผล CI | อนุญาตให้ผู้ตรวจอ่านผล CI ด้วย `gh` อย่างเดียว | ส่วน CI ปิดแล้ว ส่วนบันทึกล้าสมัยยังเปิด |
| 3 · NOT VERIFIED | รับรู้รายการที่เหลือและเลื่อนไปก่อนใช้ข้อมูลจริง | บันทึกแล้วในภาคผนวกนี้ |

หมายเหตุข้อ 1: ตาม AGENTS.md การเพิ่มคำสั่งลงทะเบียนและคำสั่งอ่านแท่งเป็นการเปลี่ยนพฤติกรรมของผลิตภัณฑ์ ผู้จัดทำจึงต้องเสนอบันทึกการเปลี่ยนแปลง (พฤติกรรมเก่าและใหม่ เวอร์ชัน การย้ายข้อมูล ผลต่อการทดสอบถอยหลัง) และเจ้าของต้องอนุมัติบันทึกนั้นก่อนลงมือ ผู้ตรวจไม่แก้โค้ด และไม่ตัดสินแทนเจ้าของว่างานนี้อยู่ในขอบเขต Phase 1 ที่อนุญาต (P01-T01 ถึง T04) หรือไม่ Phase 2 ยังไม่ได้รับอนุญาต เมื่อแก้เสร็จต้องให้ผู้ตรวจทบทวนซ้ำ การแก้ไม่ทำให้รายงานนี้กลายเป็น G1

**แก้ไขข้อเท็จจริง (2026-12-07):** เวลา "15:54 +0700" ที่ §5 P1R-006 และข้อความสรุปของผู้ตรวจระบุว่าเป็นเวลา push นั้นผิด 15:54:00 +0700 คือเวลาสร้าง commit `598d1ea` ส่วน `git reflog show --date=iso origin/master` บันทึก `update by push` ที่ 2026-12-06 22:40:33 +0700 ซึ่งตรงกับเวลาเริ่ม run 47668369495 (15:40:35Z) ผู้จัดทำ (Codex) เป็นผู้พบข้อนี้ ผลของ P1R-006 ไม่เปลี่ยน
