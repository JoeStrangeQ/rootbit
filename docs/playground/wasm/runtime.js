// Keep one interpreter startup across rapid edits. Only the newest build is sent.
(() => {
  let engine, pending, activeId, sequence = 0, ready = false, retryTimer, deadline, stall;
  // Bound both attempts together. An active build has a separate time budget.
  const STARTUP_MS = 45000, HANDSHAKE_MS = 10000, BUILD_MS = 30000;
  const report = phase => window.onCompilerPhase?.(phase);
  function limit(ms) {
    clearTimeout(deadline);
    deadline = setTimeout(() => fail(ready ? 'Build timed out. Try a smaller program.' :
      'Compiler startup timed out. Check your connection and retry.'), ms);
  }

  function reset() {
    clearTimeout(deadline);
    clearTimeout(stall);
    clearTimeout(retryTimer);
    retryTimer = null;
    engine?.terminate();
    engine = null;
    activeId = null;
    ready = false;
  }

  function fail(message) {
    reset();
    report('failed');
    pending?.reject(new Error(message));
    pending = null;
  }

  function send() {
    if (!ready || !pending || activeId) return;
    activeId = pending.request.id;
    report('building');
    try {
      engine.postMessage(pending.request);
    } catch (error) {
      fail(error.message);
    }
  }

  function start(attempt = 0) {
    retryTimer = null;
    let worker;
    try {
      worker = new Worker('worker.js?v=3');
    } catch (error) {
      fail(error.message);
      return;
    }
    engine = worker;
    report(attempt ? 'retrying' : 'starting');
    // Only retry a worker that never acknowledged startup. Once Pyodide
    // is running, a slow download must not discard the partially loaded VM.
    if (!attempt) stall = setTimeout(() => {
      if (!ready) onFailure('Compiler startup stopped responding');
    }, HANDSHAKE_MS);
    function onFailure(message) {
      if (engine !== worker) return;
      if (!ready && attempt === 0 && pending) {
        clearTimeout(stall);
        report('retrying');
        worker.terminate();
        engine = null;
        retryTimer = setTimeout(() => start(1), 400);
      } else {
        fail(message);
      }
    }
    worker.onmessageerror = () => onFailure('Could not read the compiler response');
    worker.onerror = event => {
      event.preventDefault();
      onFailure(event.message || 'Browser runtime failed');
    };
    worker.onmessage = ({data}) => {
      if (engine !== worker) return;
      if (!ready) {
        if (data.startupError) return onFailure(data.startupError);
        if (data.phase) {
          clearTimeout(stall);
          report(data.phase);
          return;
        }
        if (!data.ready) return;
        clearTimeout(stall);
        limit(BUILD_MS);
        ready = true;
        send();
        return;
      }
      if (data.id !== activeId) return;
      activeId = null;
      if (pending?.request.id !== data.id) {
        send();
        return;
      }
      clearTimeout(deadline);
      report('ready');
      if (data.error) pending.reject(new Error(data.error));
      else pending.resolve(data.result);
      pending = null;
    };
  }

  window.browserCompile = (source, fixture) => new Promise((resolve, reject) => {
    if (pending) {
      pending.reject(new Error('Replaced by a new build'));
    }
    // Keep the deadline for a busy worker even if the user keeps clicking.
    if (!pending) limit(ready ? BUILD_MS : STARTUP_MS);
    pending = {request: {id: ++sequence, source, fixture}, resolve, reject};
    if (!engine && !retryTimer) start();
    else send();
  });
})();
