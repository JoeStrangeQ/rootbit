const vscode = require('vscode');
const { execFile } = require('node:child_process');

exports.activate = function (ctx) {
  const provider = vscode.languages.registerCompletionItemProvider('rootbit', {
    provideCompletionItems(doc, pos) {
      const left = doc.lineAt(pos.line).text.slice(0,pos.character);
      const dot = left.match(/(\w+)\.\w*$/);
      let names = new Set();
      if(dot) {
        names = new Set(['key','owner','size','lamports','is_signer','is_writable']);
        for(const line of doc.getText().split('\n')) {
          const words = line.trim().split(/\s+/);
          if(words[0]!=='account'||words[1]!==dot[1])continue;
          for(const m of line.matchAll(/(\w+)\s*:/g))names.add(m[1]);
          if(words.some(w=>w==='token'||w==='token2022'))for(const k of ['balance','authority','mint','status'])names.add(k);
          if(words.includes('clockvar')){names.add('slot');names.add('unix_timestamp');}
        }
      } else {
        names = new Set('program error checked enum struct use as return input account callee pda require prove invariant ensures let var if else end invoke accept signer mut owned token token2022 mint2022 clockvar transfer_checked transfer_fee_checked muldiv muldiv_up muldiv_strict pow_scaled'.split(' '));
        for(const line of doc.getText().split('\n')){
          if(!/^\s*input\s/.test(line))continue;
          for(const field of line.matchAll(/(\w+)\s*:/g))names.add(field[1]);
        }
        for(const m of doc.getText().matchAll(/^\s*(?:account|callee|let|var|fn|error)\s+(\w+)/gm))names.add(m[1]);
      }
      return [...names].map(k=>new vscode.CompletionItem(k));
    }
  }, '.');
  ctx.subscriptions.push(provider);
  const collection = vscode.languages.createDiagnosticCollection('rootbit');
  function check(doc) {
    if (!vscode.workspace.isTrusted || doc.languageId !== 'rootbit' ||
        doc.uri.scheme !== 'file' || doc.isDirty) return;
    const exe = vscode.workspace.getConfiguration('rootbit').get('compiler', 'rootbit');
    const version = doc.version;
    execFile(exe, ['check', '--', doc.uri.fsPath], {timeout:15000, shell:false}, (err, out, stderr) => {
      if (doc.isClosed || version !== doc.version) return;
      if (!err) {collection.delete(doc.uri); return;}
      const msg = stderr.trim().split('error: ').pop() || err.message;
      const n = Number((msg.match(/line (\d+)/) || [0,1])[1]);
      const range = doc.lineAt(Math.min(doc.lineCount-1,Math.max(n-1,0))).range;
      collection.set(doc.uri,[new vscode.Diagnostic(range,msg,vscode.DiagnosticSeverity.Error)]);
    });
  }
  ctx.subscriptions.push(collection,vscode.workspace.onDidOpenTextDocument(check),
    vscode.workspace.onDidSaveTextDocument(check),
    vscode.workspace.onDidCloseTextDocument(d => collection.delete(d.uri)));
  vscode.workspace.textDocuments.forEach(check);
};
