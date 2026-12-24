// Keep one interpreter startup across rapid edits. Only the newest build is sent.
(() => {
  let engine, pending, activeId, sequence = 0, ready = false, retryTimer, deadline;

  function reset() {
    clearTimeout(deadline);
    clearTimeout(retryTimer);
    retryTimer = null;
    engine?.terminate();
    engine = null;
    activeId = null;
    ready = false;
  }

  function fail(message) {
    reset();
    pending?.reject(new Error(message));
    pending = null;
  }

  function send() {
    if (!ready || !pending || activeId) return;
    activeId = pending.request.id;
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
      worker = new Worker('worker.js?v=2');
    } catch (error) {
      fail(error.message);
      return;
    }
    engine = worker;
    function onFailure(message) {
      if (engine !== worker) return;
      if (!ready && attempt === 0 && pending) {
        worker.terminate();
        engine = null;
        retryTimer = setTimeout(() => start(1), 400);
      } else {
        fail(message);
      }
    }
    worker.onerror = event => {
      event.preventDefault();
      onFailure(event.message || 'Browser runtime failed');
    };
    worker.onmessage = ({data}) => {
      if (engine !== worker) return;
      if (!ready) {
        if (data.startupError) return onFailure(data.startupError);
        if (!data.ready) return;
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
    if (!pending) deadline = setTimeout(() => fail('Compiler timed out. Press Compile to retry.'), 45000);
    pending = {request: {id: ++sequence, source, fixture}, resolve, reject};
    if (!engine && !retryTimer) start();
    else send();
  });
})();
