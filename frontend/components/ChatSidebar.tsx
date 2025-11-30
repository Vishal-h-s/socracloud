"use client";
import { useState, useRef, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import MermaidDiagram from './MermaidDiagram';

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

interface ChatSidebarProps {
  messages: Message[];
  onSendMessage: (message: string) => void;
  isCorrect: boolean;
  encouragement?: string;
  onClear?: () => void;
}

export default function ChatSidebar({ messages, onSendMessage, isCorrect, encouragement, onClear }: ChatSidebarProps) {
  const [input, setInput] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (input.trim()) {
      onSendMessage(input);
      setInput('');
    }
  };

  // Custom renderer for Markdown + Mermaid
  const renderContent = (content: string) => {
    const components = {
      code({ node, inline, className, children, ...props }: any) {
        const match = /language-(\w+)/.exec(className || '');
        const isMermaid = match && match[1] === 'mermaid';
        if (!inline && isMermaid) {
          return <MermaidDiagram chart={String(children).replace(/\n$/, '')} />;
        }
        return (
          <code className={`${className} bg-gray-700 px-1 rounded`} {...props}>
            {children}
          </code>
        );
      }
    };
    return (
      <ReactMarkdown remarkPlugins={[remarkGfm]} components={components}>
        {content}
      </ReactMarkdown>
    );
  };

  return (
    <div className="flex flex-col h-full bg-gray-900">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-gray-800 bg-gray-900">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center">
            <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" /></svg>
          </div>
          <div>
            <h2 className="text-sm font-semibold text-gray-100">AI Teacher</h2>
            <p className="text-[10px] text-gray-400">Socratic Mode</p>
          </div>
        </div>
        {onClear && (
            <button onClick={onClear} className="text-xs text-red-400 hover:text-red-300">Clear</button>
        )}
      </div>

      {/* Success Banner */}
      {isCorrect && encouragement && (
        <div className="m-4 p-4 bg-green-900/30 border border-green-700/50 rounded-lg">
          <h3 className="text-sm font-bold text-green-400">Success!</h3>
          <p className="text-xs text-green-200 mt-1">{encouragement}</p>
        </div>
      )}

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-gray-950">
        {messages.length === 0 && (
          <div className="text-center mt-10 text-gray-600 text-sm">
            <p>Ready to help!</p>
          </div>
        )}
        {messages.map((message, index) => (
          <div key={index} className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={`max-w-[90%] rounded-xl px-4 py-3 shadow-sm text-sm ${
                message.role === 'user' ? 'bg-blue-700 text-white' : 'bg-gray-800 text-gray-200 border border-gray-700'
            }`}>
              <div className="prose prose-invert prose-sm max-w-none">
                {renderContent(message.content)}
              </div>
            </div>
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="p-3 border-t border-gray-800 bg-gray-900">
        <form onSubmit={handleSubmit} className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Explain your logic or ask for a hint..."
            className="flex-1 px-3 py-2 bg-gray-800 border border-gray-700 rounded text-sm text-white focus:outline-none focus:border-blue-500"
          />
          <button type="submit" disabled={!input.trim()} className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded text-sm font-medium disabled:opacity-50">
            Send
          </button>
        </form>
      </div>
    </div>
  );
}