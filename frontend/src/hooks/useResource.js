import { useCallback, useEffect, useState } from 'react';
import { request } from '../services/api';

export function useResource(path, interval = 0, pollWhile = null) {
  const [state, setState] = useState({ data: null, error: '', loading: true });
  const [revision, setRevision] = useState(0);
  const refresh = useCallback(() => setRevision(n => n + 1), []);
  useEffect(() => {
    if (!path) { setState({ data: null, error: '', loading: false }); return; }
    const controller = new AbortController(); let timer; let failures = 0;
    setState({ data: null, error: '', loading: true });
    const load = async () => {
      let shouldPoll = true;
      try {
        const data = await request(path, { signal: controller.signal });
        failures = 0; shouldPoll = !pollWhile || pollWhile(data);
        if (!controller.signal.aborted) setState({ data, error: '', loading: false });
      } catch (error) {
        failures += 1;
        if (!controller.signal.aborted) setState(previous => ({ ...previous, error: error.message, loading: false }));
      }
      if (interval && shouldPoll && failures < 3 && !controller.signal.aborted) timer = setTimeout(load, interval * 2 ** failures);
    };
    load();
    return () => { controller.abort(); clearTimeout(timer); };
  }, [path, revision, interval, pollWhile]);
  return { ...state, refresh };
}
