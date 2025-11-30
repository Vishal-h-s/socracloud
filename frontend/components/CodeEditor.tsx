"use client";

import { useMemo } from 'react';
import CodeMirror from '@uiw/react-codemirror';
import { javascript } from '@codemirror/lang-javascript';
import { python } from '@codemirror/lang-python';
import { cpp } from '@codemirror/lang-cpp';
import { java } from '@codemirror/lang-java';
import { oneDark } from '@codemirror/theme-one-dark';
import { EditorView, Decoration } from '@codemirror/view';
import { Extension, RangeSetBuilder } from '@codemirror/state';
// 1. Ensure these are imported
import { autocompletion, CompletionContext } from '@codemirror/autocomplete'; 

interface CodeEditorProps {
  value: string;
  onChange: (value: string) => void;
  highlightedLines: number[];
  language?: 'javascript' | 'python' | 'cpp' | 'java';
}

// 2. THE MEGA LIST (Keywords + STL + Types)
function myCppCompletions(context: CompletionContext) {
  let word = context.matchBefore(/\w*/)
  if (!word || (word.from == word.to && !context.explicit)) return null
  
  return {
    from: word.from,
    options: [
      // --- C++ KEYWORDS (Restored) ---
      {label: "int", type: "keyword"},
      {label: "void", type: "keyword"},
      {label: "return", type: "keyword"},
      {label: "if", type: "keyword"},
      {label: "else", type: "keyword"},
      {label: "for", type: "keyword", apply: "for (int i = 0; i < n; i++) {\n\t\n}"},
      {label: "while", type: "keyword"},
      {label: "do", type: "keyword"},
      {label: "switch", type: "keyword"},
      {label: "case", type: "keyword"},
      {label: "break", type: "keyword"},
      {label: "continue", type: "keyword"},
      {label: "const", type: "keyword"},
      {label: "class", type: "keyword"},
      {label: "struct", type: "keyword"},
      {label: "public", type: "keyword"},
      {label: "private", type: "keyword"},
      {label: "include", type: "keyword", apply: "#include < >"},
      {label: "true", type: "keyword"},
      {label: "false", type: "keyword"},
      {label: "auto", type: "keyword"},
      
      // --- STL HEADERS ---
      {label: "iostream", type: "class", apply: "iostream"},
      {label: "vector", type: "class", apply: "vector"},
      {label: "string", type: "class", apply: "string"},
      {label: "algorithm", type: "class", apply: "algorithm"},
      {label: "map", type: "class", apply: "map"},
      {label: "set", type: "class", apply: "set"},
      
      // --- COMMON TYPES & FUNCTIONS ---
      {label: "std", type: "namespace"},
      {label: "cout", type: "variable", detail: "std::cout"},
      {label: "cin", type: "variable", detail: "std::cin"},
      {label: "endl", type: "variable", detail: "std::endl"},
      {label: "vector", type: "type", apply: "vector<int> v;"},
      {label: "string", type: "type"},
      {label: "pair", type: "type"},
      
      // --- SNIPPETS (The "Pro" Stuff) ---
      {label: "main", type: "function", detail: "Main Function", apply: "int main() {\n\t\n\treturn 0;\n}"},
      {label: "us", type: "text", detail: "using namespace std", apply: "using namespace std;"},
    ]
  }
}

export default function CodeEditor({
  value,
  onChange,
  highlightedLines,
  language = 'javascript'
}: CodeEditorProps) {

  const extensions = useMemo(() => {
    // 3. Select Base Language
    const languageExtension = () => {
      if (language === 'python') return python();
      if (language === 'cpp') return cpp();
      if (language === 'java') return java();
      return javascript(); 
    };

    const exts: Extension[] = [
      languageExtension(),
      EditorView.theme({
        '&': { height: '100%', fontSize: '14px' },
        '.cm-scroller': { overflow: 'auto', fontFamily: 'monospace' },
        '.cm-content': { padding: '12px 0' },
        '.cm-line': { padding: '0 8px' },
        '.highlighted-line': { 
            backgroundColor: 'rgba(135, 206, 235, 0.15)', 
            borderLeft: '3px solid #60a5fa',
            paddingLeft: '5px !important'
        }
      }),
    ];

    // 4. Force Autocomplete to Active
    // If C++, use our custom list. 
    // If others, use default autocompletion() which enables standard keywords.
    if (language === 'cpp') {
       exts.push(autocompletion({ override: [myCppCompletions] }));
    } else {
       exts.push(autocompletion());
    }

    // Line Highlighting Logic
    if (highlightedLines.length > 0) {
      exts.push(
        EditorView.decorations.of((view: EditorView) => {
          const builder = new RangeSetBuilder<Decoration>();
          const lineDeco = Decoration.line({ class: 'highlighted-line' });
          for (const ln of highlightedLines) {
            if (ln >= 1 && ln <= view.state.doc.lines) {
              const line = view.state.doc.line(ln);
              builder.add(line.from, line.from, lineDeco);
            }
          }
          return builder.finish();
        })
      );
    }

    return exts;
  }, [language, highlightedLines]);

  return (
    <div className="h-full w-full rounded-lg overflow-hidden border border-white/5 bg-[#1e1e1e]">
      <CodeMirror
        value={value}
        height="100%"
        theme={oneDark}
        extensions={extensions}
        onChange={(val) => onChange(val)}
        // We keep basicSetup for other niceties (history, brackets), 
        // but we handled autocompletion explicitly above.
        basicSetup={{
          lineNumbers: true,
          highlightActiveLineGutter: true,
          closeBrackets: true,
          history: true,
          indentOnInput: true,
          autocompletion: false,
        }}
        style={{ height: '100%', fontSize: '14px' }}
      />
    </div>
  );
}