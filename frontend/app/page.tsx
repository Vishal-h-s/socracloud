"use client";
import { useState } from 'react';
import CodeEditor from '@/components/CodeEditor';
import ChatSidebar from '@/components/ChatSidebar';

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

export default function Home() {
  // --- STATE ---
  const [question, setQuestion] = useState('');
  const [code, setCode] = useState('');
  const [highlightedLines, setHighlightedLines] = useState<number[]>([]);
  
  const [messages, setMessages] = useState<Message[]>([]);
  const [fullHistory, setFullHistory] = useState<Message[]>([]);

  const [isCorrect, setIsCorrect] = useState(false);
  const [encouragement, setEncouragement] = useState<string>('');
  
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [isExecuting, setIsExecuting] = useState(false);

  const [consoleOutput, setConsoleOutput] = useState('');
  const [complexityData, setComplexityData] = useState<any>(null);
  const [language, setLanguage] = useState<'javascript' | 'python' | 'cpp'>('python');

  // --- HANDLERS ---
  const runCode = async () => {
    if (!code.trim()) { alert('Please enter code to run'); return; }
    setIsExecuting(true);
    setConsoleOutput('Compiling & Running...');
    try {
      const response = await fetch('http://localhost:8000/api/execute', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code, language }),
      });
      if (!response.ok) throw new Error('Execution failed');
      const data = await response.json();
      setConsoleOutput(data.output || 'No output.');
      if(data.is_error) setConsoleOutput((prev) => `Error:\n${data.output}`);
    } catch (error) {
      setConsoleOutput('Error: Connection failed.');
    } finally {
      setIsExecuting(false);
    }
  };

  const analyzeCode = async (historyOverride?: Message[]) => {
    const historyToSend = historyOverride || fullHistory;
    if (!question.trim() || !code.trim()) { alert('Please enter both a question and code'); return; }

    setIsAnalyzing(true);
    setComplexityData(null);
    setConsoleOutput("Analyzing...");

    try {
      const response = await fetch('http://localhost:8000/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          question, code, language: language || "python",
          previously_highlighted: highlightedLines,
          chat_history: historyToSend,
        }),
      });

      if (!response.ok) throw new Error('Failed to analyze code');
      const data = await response.json();

      if (data.execution_output !== undefined) setConsoleOutput(data.execution_output);
      else setConsoleOutput("No output returned.");

      setComplexityData(data.complexity_analysis);
      setHighlightedLines(data.lines_to_highlight);

      const aiMessage: Message = { role: 'assistant', content: data.message };
      setMessages((prev) => [...prev, aiMessage]);
      setFullHistory((prev) => [...prev, aiMessage]);

      setIsCorrect(data.is_correct);
      setEncouragement(data.encouragement || '');
    } catch (error) {
      console.error(error);
      setConsoleOutput('Error: Analysis failed.');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleSendMessage = (message: string) => {
    const newUserMsg: Message = { role: 'user', content: message };
    setMessages((prev) => [...prev, newUserMsg]);
    const newHistory = [...fullHistory, newUserMsg];
    setFullHistory(newHistory);
    setTimeout(() => analyzeCode(newHistory), 100);
  };

  const handleClearMessages = () => {
    if (window.confirm('Clear chat UI? (AI context will be remembered)')) {
      setMessages([]);
      setHighlightedLines([]);
      setIsCorrect(false);
      setEncouragement('');
    }
  };

  return (
    <div className="flex flex-col h-screen bg-neutral-950 text-neutral-200 overflow-hidden font-sans selection:bg-blue-500/30">
      
      {/* 1. HEADER */}
      <header className="flex-none px-6 py-3 border-b border-white/5 bg-neutral-900/50 backdrop-blur-md z-10 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 bg-gradient-to-br from-blue-600 to-indigo-600 rounded-lg shadow-inner flex items-center justify-center border border-white/10">
            <span className="text-white font-bold text-lg">S</span>
          </div>
          <div>
            <h1 className="text-lg font-bold tracking-tight text-white">SocraCode</h1>
            <p className="text-[11px] text-neutral-400 font-medium tracking-wide uppercase">Socratic Tutor</p>
          </div>
        </div>
        
        {/* Language Selector in Header for cleaner look */}
        <div className="flex items-center gap-3">
            {complexityData && (
                <div className={`flex items-center gap-2 px-3 py-1.5 rounded-full border text-xs font-medium animate-in fade-in zoom-in duration-300 ${
                    complexityData.complexity_score > 10 
                    ? 'bg-red-500/10 border-red-500/20 text-red-400' 
                    : 'bg-emerald-500/10 border-emerald-500/20 text-emerald-400'
                }`}>
                   <span>Complexity Score: {complexityData.complexity_score}</span>
                </div>
            )}
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value as any)}
              className="bg-neutral-800 border border-white/10 rounded-lg px-3 py-1.5 text-xs text-neutral-300 focus:outline-none focus:ring-2 focus:ring-blue-500/50 transition-all hover:bg-neutral-700"
            >
              <option value="python">Python</option>
              <option value="javascript">JavaScript</option>
              <option value="cpp">C/C++</option>
              <option value="java">Java</option>
            </select>
        </div>
      </header>

      {/* 2. MAIN LAYOUT GRID */}
      <div className="flex-1 p-4 gap-4 flex flex-col min-h-0">
        
        {/* TOP: Question Input (Card) */}
        <div className="flex-none bg-neutral-900/50 border border-white/5 rounded-2xl p-4 flex gap-4 shadow-sm hover:border-white/10 transition-colors">
            <div className="flex-1 relative group">
                <textarea
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                placeholder="Paste your problem statement here..."
                className="w-full h-full bg-transparent text-sm text-neutral-200 placeholder-neutral-600 resize-none outline-none"
                rows={2}
                />
            </div>
            
            {/* Action Buttons */}
            <div className="flex items-start gap-2 border-l border-white/5 pl-4">
                <button
                    onClick={runCode}
                    disabled={isExecuting || isAnalyzing}
                    className="flex flex-col items-center justify-center w-16 h-full gap-1 rounded-xl bg-emerald-600/10 text-emerald-500 border border-emerald-500/20 hover:bg-emerald-600/20 hover:border-emerald-500/40 hover:scale-[1.02] active:scale-95 transition-all disabled:opacity-50 disabled:cursor-not-allowed group"
                >
                    <span className="text-xl">▶</span>
                    <span className="text-[10px] font-semibold">{isExecuting ? '...' : 'Run'}</span>
                </button>
                <button
                    onClick={() => analyzeCode()}
                    disabled={isAnalyzing}
                    className="flex flex-col items-center justify-center w-16 h-full gap-1 rounded-xl bg-blue-600/10 text-blue-400 border border-blue-500/20 hover:bg-blue-600/20 hover:border-blue-500/40 hover:scale-[1.02] active:scale-95 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
                >
                    <span className="text-xl">✨</span>
                    <span className="text-[10px] font-semibold">{isAnalyzing ? '...' : 'Ask AI'}</span>
                </button>
            </div>
        </div>

        {/* BOTTOM: Split Pane (Editor + Terminal | Chat) */}
        <div className="flex-1 flex gap-4 min-h-0">
            
            {/* LEFT COLUMN: Editor & Terminal */}
            <div className="flex-1 flex flex-col gap-4 min-w-0">
                
                {/* Editor Card */}
                <div className="flex-1 bg-neutral-900 border border-white/5 rounded-2xl overflow-hidden shadow-sm relative group">
                    <div className="absolute top-3 right-4 z-10 pointer-events-none opacity-0 group-hover:opacity-100 transition-opacity">
                         <span className="text-[10px] text-neutral-500 bg-neutral-900/80 px-2 py-1 rounded border border-white/5">Editor</span>
                    </div>
                    <CodeEditor
                        value={code}
                        onChange={setCode}
                        highlightedLines={highlightedLines}
                        language={language}
                    />
                </div>

                {/* Terminal Card */}
                <div className="h-48 bg-black border border-white/10 rounded-2xl overflow-hidden flex flex-col shadow-inner">
                    <div className="px-4 py-2 bg-white/5 border-b border-white/5 flex justify-between items-center">
                        <span className="text-[11px] font-mono text-neutral-500 uppercase tracking-wider">Console Output</span>
                        <div className="flex gap-1.5">
                            <div className="w-2.5 h-2.5 rounded-full bg-red-500/20"></div>
                            <div className="w-2.5 h-2.5 rounded-full bg-yellow-500/20"></div>
                            <div className="w-2.5 h-2.5 rounded-full bg-green-500/20"></div>
                        </div>
                    </div>
                    <pre className={`flex-1 p-4 font-mono text-xs overflow-auto leading-relaxed ${consoleOutput.toLowerCase().includes('error') ? 'text-red-400' : 'text-neutral-400'}`}>
                        {consoleOutput || '// Output will appear here...'}
                    </pre>
                </div>
            </div>

            {/* RIGHT COLUMN: Chat Card */}
            <div className="w-[400px] flex-none bg-neutral-900 border border-white/5 rounded-2xl overflow-hidden shadow-sm flex flex-col">
                <ChatSidebar
                    messages={messages}
                    onSendMessage={handleSendMessage}
                    isCorrect={isCorrect}
                    encouragement={encouragement}
                    onClear={handleClearMessages}
                />
            </div>

        </div>
      </div>
    </div>
  );
}