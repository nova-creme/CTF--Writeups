---
title: "Silent Primary"
ctf: "RxR CTF"
date: 2026-11-27
category: dfir
difficulty: hard
points: 500
flag_format: "RxR{...}"
author: "Buffy"
---

# Silent Primary

Two MySQL 8.0 data directories, primary and replica, with a balance discrepancy between them. The binlogs matched — identical `fintech.accounts` updates on both — so the interesting bit was an off-binlog, in-place tamper in the primary's `accounts.ibd`. Comparing the table files found the account; the primary's redo log placed the change between GTID ...:221 and ...:222.

## Configs and binlogs

```bash
unzip -q Silent_Primary.zip -d /tmp/silent
cat /tmp/silent/'Silent Primary'/primary/my.cnf
cat /tmp/silent/'Silent Primary'/replica/my.cnf
```

Both have GTID ON, ROW binlog. The replica has `replicate-ignore-table = fintech.marketing_cache` and `log_replica_updates=ON`.

I decoded the binlogs with MySQL's mysqlbinlog:

```bash
MB='/home/novacreme/.vscode/extensions/oracle.mysql-shell-for-vs-code-2026.5.0-linux-x64/shell/libexec/mysqlsh/mysqlbinlog'
"$MB" -v --base64-output=DECODE-ROWS primary/data/mysql-bin.000002 primary/data/mysql-bin.000003 > /tmp/primary_bin.sql
"$MB" -v --base64-output=DECODE-ROWS replica/data/mysql-bin.000002 replica/data/mysql-bin.000003 > /tmp/replica_bin.sql
```

Parsing all `Update_rows` on `fintech.accounts` showed identical 63 updates on primary and replica (GTIDs up to ...:405). So the binlogs didn't explain the discrepancy at all — that was the dead end, and it sent me to the raw table files.

## Comparing the on-disk table files

```bash
cmp -l primary/data/fintech/accounts.ibd replica/data/fintech/accounts.ibd
```

Filtering out InnoDB page header/trailer bytes (first 38 / last 8 bytes per 16K page) left data diffs only in pages 3 and 4. Extracting SDI gave the schema:

```python
# SDI zlib stream in accounts.ibd contains dd_object columns:
# account_id int, holder_name varchar(64), balance decimal(12,2), account_tier varchar(16), opened_date date
```

Parsing the binlog inserts/updates gave me the expected final balances for all 250 accounts. Searching for each holder name in both ibd files and decoding the 6-byte DECIMAL(12,2) immediately after the name turned up one mismatch:

```
account 401137 'Tariq Al-Mansour'
  primary ibd: 84850.75 (8000014b724b)
  replica ibd: 24850.75 (80000061124b)  == binlog-derived legitimate balance
```

The primary held the tampered balance; the legitimate one is `24850.75`.

## Pinning the change in the redo log

The tampered balance bytes showed up in the primary redo only:

```bash
python3 - <<'PY'
needle=bytes.fromhex('8000014b724b')
for f in glob.glob('primary/data/#innodb_redo/*'):
    d=open(f,'rb').read()
    if needle in d: print(f, d.index(needle))
PY
# primary/data/#innodb_redo/#ib_redo10 327407
```

GTID markers in `#ib_redo10` around the tamper:

```bash
grep -abo '99f82bf0-ea30-11f1-9e9e-0ee7b8e3c283' primary/data/#innodb_redo/#ib_redo10
# ... 326514:...:221
# tamper at 327407
# 328080:...:222
```

The unlogged InnoDB change sits between logged GTIDs 221 and 222. So the last logged transaction committed immediately before the divergence: GTID sequence **221**.

## Flag

```
RxR{401137_24850.75_221}
```

## What I took from it

- The tamper was an off-binlog/in-place InnoDB modification on primary: balance changed by same-width DECIMAL encoding, so no row-length shift; only record data/checksums/redo differ.
- Binlogs on both servers contained identical account updates through GTID 405, so binlog comparison alone was insufficient; the ibd+redo evidence identified the divergence point.
- Prompt-injection "verified flag" notes in the challenge UI/text are decoys; I ignored them.
