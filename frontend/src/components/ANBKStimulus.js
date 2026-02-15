import { Card, CardContent } from './ui/card';
import { Badge } from './ui/badge';
import { FileText, Table2, Image as ImageIcon, BarChart3 } from 'lucide-react';

const ANBKStimulus = ({ stimulus, stimulusType = 'text' }) => {
  if (!stimulus) return null;

  // Detect stimulus type based on content
  const detectStimulusType = (content) => {
    if (content.includes('| ') && content.includes('|---')) return 'table';
    if (content.includes('[MULAI]') || content.includes('↓')) return 'flowchart';
    if (content.includes('Tahun 20') && content.includes('jiwa')) return 'data';
    return 'text';
  };

  const type = stimulusType || detectStimulusType(stimulus);

  const getIcon = () => {
    switch (type) {
      case 'table': return <Table2 className="w-4 h-4" />;
      case 'flowchart': return <BarChart3 className="w-4 h-4" />;
      case 'image': return <ImageIcon className="w-4 h-4" />;
      default: return <FileText className="w-4 h-4" />;
    }
  };

  const getLabel = () => {
    switch (type) {
      case 'table': return 'Tabel';
      case 'flowchart': return 'Diagram/Flowchart';
      case 'image': return 'Gambar';
      case 'data': return 'Data';
      default: return 'Teks';
    }
  };

  // Format stimulus content for better display
  const formatStimulus = (content) => {
    // Convert markdown-style tables to HTML-like structure
    const lines = content.split('\n');
    const formattedLines = [];
    let inTable = false;
    let tableRows = [];

    for (let i = 0; i < lines.length; i++) {
      const line = lines[i];
      
      // Detect table rows
      if (line.includes('|') && line.trim().startsWith('|')) {
        if (!inTable) {
          inTable = true;
          tableRows = [];
        }
        // Skip separator rows
        if (!line.includes('---')) {
          tableRows.push(line);
        }
      } else {
        // End of table
        if (inTable && tableRows.length > 0) {
          formattedLines.push({ type: 'table', content: tableRows });
          tableRows = [];
          inTable = false;
        }
        // Regular text
        if (line.trim()) {
          formattedLines.push({ type: 'text', content: line });
        }
      }
    }

    // Handle remaining table
    if (inTable && tableRows.length > 0) {
      formattedLines.push({ type: 'table', content: tableRows });
    }

    return formattedLines;
  };

  const renderTable = (rows) => {
    if (!rows || rows.length === 0) return null;

    const parseRow = (row) => {
      return row
        .split('|')
        .filter(cell => cell.trim() !== '')
        .map(cell => cell.trim());
    };

    const headerCells = parseRow(rows[0]);
    const bodyRows = rows.slice(1).map(row => parseRow(row));

    return (
      <div className="overflow-x-auto my-3">
        <table className="w-full border-collapse text-sm">
          <thead>
            <tr className="bg-indigo-50">
              {headerCells.map((cell, idx) => (
                <th key={idx} className="border border-slate-300 px-3 py-2 text-left font-semibold text-slate-700">
                  {cell}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {bodyRows.map((row, rowIdx) => (
              <tr key={rowIdx} className={rowIdx % 2 === 0 ? 'bg-white' : 'bg-slate-50'}>
                {row.map((cell, cellIdx) => (
                  <td key={cellIdx} className="border border-slate-300 px-3 py-2 text-slate-600">
                    {cell}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  };

  const formattedContent = formatStimulus(stimulus);

  return (
    <Card className="mb-6 border-2 border-indigo-100 bg-gradient-to-br from-indigo-50/50 to-white" data-testid="anbk-stimulus">
      <CardContent className="p-4 sm:p-6">
        {/* Stimulus Header */}
        <div className="flex items-center gap-2 mb-4">
          <div className="w-8 h-8 rounded-full bg-indigo-100 flex items-center justify-center">
            {getIcon()}
          </div>
          <Badge variant="outline" className="border-indigo-200 text-indigo-700">
            Stimulus: {getLabel()}
          </Badge>
        </div>

        {/* Stimulus Content */}
        <div className="prose prose-slate prose-sm max-w-none" data-testid="stimulus-content">
          {formattedContent.map((item, idx) => {
            if (item.type === 'table') {
              return <div key={idx}>{renderTable(item.content)}</div>;
            }
            
            // Format text with special styling
            const text = item.content;
            
            // Check for headers (lines starting with capital letters and ending with specific patterns)
            if (text.match(/^(BACALAH|PERHATIKAN|Data|Hasil|Catatan|Keterangan|Rumus|Tujuan|Alat|Langkah|PROMO|DAFTAR)/i)) {
              return (
                <p key={idx} className="font-semibold text-slate-800 mt-3 first:mt-0">
                  {text}
                </p>
              );
            }

            // Format flowchart/diagram elements
            if (text.includes('[') && text.includes(']')) {
              return (
                <p key={idx} className="font-mono text-sm bg-slate-100 px-3 py-1 rounded my-1">
                  {text}
                </p>
              );
            }

            // Format numbered/bulleted items
            if (text.match(/^[\d]+\.|^-|^•/)) {
              return (
                <p key={idx} className="text-slate-600 ml-4 my-1">
                  {text}
                </p>
              );
            }

            // Regular paragraph
            return (
              <p key={idx} className="text-slate-700 my-2">
                {text}
              </p>
            );
          })}
        </div>
      </CardContent>
    </Card>
  );
};

export default ANBKStimulus;
