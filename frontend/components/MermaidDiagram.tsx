"use client";
import React, { useEffect, useRef, useState } from 'react';
import mermaid from 'mermaid';

mermaid.initialize({
  startOnLoad: false,
  theme: 'base',
  securityLevel: 'loose',
  suppressErrorRendering: true,
  themeVariables: {
    darkMode: true,
    primaryColor: '#1e293b',
    lineColor: '#38bdf8',
    textColor: '#f8fafc',
    mainBkg: '#1e293b',
    nodeBorder: '#94a3b8',
  }
});


// ... (Keep your mermaid.initialize code here) ...

export default function MermaidDiagram({ chart }: { chart: string }) {
  const ref = useRef<HTMLDivElement>(null);
  const [isError, setIsError] = useState(false);
  const [svgCode, setSvgCode] = useState<string>('');

  useEffect(() => {
    if (!chart || !ref.current) return;

    const render = async () => {
      try {
        setIsError(false);
        const id = `mermaid-${Math.random().toString(36).substr(2, 9)}`;
        await mermaid.parse(chart);
        const { svg } = await mermaid.render(id, chart);
        setSvgCode(svg);
        if (ref.current) ref.current.innerHTML = svg;
      } catch (error) {
        console.error("Mermaid Syntax Error:", error);
        setIsError(true);
      }
    };
    render();
  }, [chart]);

  const handleOpenNewTab = () => {
    if (!svgCode) return;
    const htmlContent = `
      <!DOCTYPE html>
      <html>
        <head>
          <title>Mermaid Diagram</title>
          <style>
            body { background-color: #0f172a; margin: 0; display: flex; justify-content: center; align-items: center; min-height: 100vh; padding: 20px; }
            svg { max-width: 100%; height: auto; }
            /* Force colors */
            .node rect, .node circle { fill: #1e293b; stroke: #94a3b8; }
            .node .label { color: #f8fafc; }
            text { fill: #f8fafc !important; font-family: sans-serif; }
            path, line { stroke: #38bdf8 !important; stroke-width: 2px; }
          </style>
        </head>
        <body>${svgCode}</body>
      </html>
    `;
    const blob = new Blob([htmlContent], { type: 'text/html' });
    const url = URL.createObjectURL(blob);
    window.open(url, '_blank');
  };

  if (isError) return null;

  return (
    <div className="my-4 border border-gray-700 rounded-lg overflow-hidden bg-gray-800">
      
      {/* 1. VISIBLE HEADER BAR */}
      <div className="flex justify-between items-center px-3 py-2 bg-gray-900 border-b border-gray-700">
        <span className="text-xs text-gray-400 font-mono">Visualization</span>
        <button 
          onClick={handleOpenNewTab}
          className="flex items-center gap-1 text-xs text-blue-400 hover:text-blue-300 transition-colors"
        >
          <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"></path></svg>
          Open in New Tab
        </button>
      </div>

      {/* 2. THE DIAGRAM (Still clickable, but now obvious) */}
      <div 
        onClick={handleOpenNewTab}
        className="p-4 overflow-x-auto flex justify-center cursor-pointer hover:bg-gray-750 transition-colors [&_svg]:max-w-full [&_text]:fill-white [&_path]:stroke-blue-400 [&_line]:stroke-blue-400"
        ref={ref}
        title="Click to enlarge"
      />
    </div>
  );
}