(async () => {
  const el = id => document.getElementById(id);
  const add = (parent, tag, text) => {
    const child = document.createElement(tag);
    child.textContent = text;
    parent.append(child);
    return child;
  };
  try {
    const response = await fetch('/explore/ecosystem.json');
    if (!response.ok) throw Error('Snapshot unavailable');
    const data = await response.json();
    const repos = Object.entries(data.repositories).filter(([name, count]) =>
      /^[\w.-]+\/[\w.-]+$/.test(name) && Number.isSafeInteger(count) && count > 0
    ).sort((a,b) => b[1]-a[1]);
    const external = repos.filter(([name]) => !/^srmessisol\//i.test(name));
    const total = repos.reduce((sum, [,n]) => sum+n, 0);
    if (total !== data.paths || !repos.length) throw Error('Incomplete sample');
    el('sample-date').textContent = 'GitHub sample · '+data.date+' UTC';
    for (const [value, label] of [
      [external.length, 'External repos with .root files'],
      [data.external_only_blobs, 'External-only files by content'],
      [data.active_authors, 'Commit authors · 30 days'],
      [data.pypi_last_month ?? 'N/A', 'PyPI downloads · last month']
    ]) {
      const card = add(el('ecosystem-stats'),'section','');
      add(card,'strong',value);
      add(card,'span',label);
    }
    el('file-count').textContent = total+' paths · '+data.distinct_blobs+' unique files by content';
    const limited = data.capped || [];
    el('history-note').textContent = limited.length
      ? 'Commit history reached the 100-commit limit for '+limited.join(' and ')+'. Only the author sample uses this limit. File counts use complete default-branch trees.'
      : 'No commit history reached the sample limit.';
    function render() {
      const list = el('repo-list');
      list.replaceChildren();
      for (const [name,count] of el('external').checked ? external : repos) {
        const row = add(list,'li','');
        const link = add(row,'a',name);
        link.href = 'https://github.com/'+name;
        const bar = add(row,'meter','');
        bar.max = repos[0][1];
        bar.value = count;
        bar.setAttribute('aria-label',name+' .root files');
        add(row,'span',count);
      }
    }
    el('external').onchange = render;
    render();
  } catch {
    el('sample-date').textContent = 'GitHub sample unavailable';
  }
})();
