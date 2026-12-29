"""Same as "Liftoff AI.bat" (page + vJoy bridge), but also saves EVERY Liftoff telemetry packet.

Put this file next to live_telemetry.py and start it instead of "Liftoff AI.bat" (Liftoff is not started for you).
Result: liftoff-raw-<date>.csv in the same folder. The normal log has only 5 rows per second, too few to measure motor lag.
"""
import atexit, os, struct, sys, time, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)


def main():
    import live_telemetry as lt
    path = time.strftime('liftoff-raw-%Y%m%d-%H%M%S.csv')
    fh = open(path, 'w', newline='')
    atexit.register(fh.close)
    count = [0]
    parse = lt.liftoff_parse

    def parse_and_save(data, fmt):
        if not count[0]:
            fh.write('# ' + ','.join(fmt) + '\n')
            print(f'\nRecording to {os.path.join(HERE, path)}', flush=True)
        n = len(data) // 4                       # float32 values; the motor count at the end is one byte, so keep the raw bytes too
        vals = struct.unpack(f'<{n}f', data[:n * 4])
        fh.write(f'{time.perf_counter():.4f},{data.hex()},' + ','.join(f'{v:.6g}' for v in vals[:20]) + '\n')
        count[0] += 1
        if count[0] % 200 == 0:
            fh.flush()
        return parse(data, fmt)

    lt.liftoff_parse = parse_and_save
    sys.argv = ['live_telemetry.py', '--liftoff', '--vjoy'] + sys.argv[1:]
    try:
        lt.main()
    finally:
        fh.close()
        print(f'\nSaved {count[0]} packets: {os.path.join(HERE, path)}')


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        pass
    except Exception:
        traceback.print_exc()
    input('Enter to close')
