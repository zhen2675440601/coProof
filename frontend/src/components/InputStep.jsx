import { useState } from 'react'
import { FileText, Upload, Type, Settings } from 'lucide-react'
import ModelConfig from './ModelConfig'

export default function InputStep({ onStartAnalysis, isAnalyzing }) {
  const [inputMethod, setInputMethod] = useState('text')
  const [textContent, setTextContent] = useState('')
  const [file, setFile] = useState(null)
  const [modelConfig, setModelConfig] = useState({
    provider: 'ollama',
    modelName: 'qwen2.5',
    apiKey: '',
    baseUrl: ''
  })

  const handleAnalyze = () => {
    const data = {
      inputMethod,
      textContent,
      file,
      modelConfig
    }
    onStartAnalysis(data)
  }

  const isDisabled = isAnalyzing || (inputMethod === 'text' && !textContent.trim()) || (inputMethod === 'file' && !file)

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-white mb-6">请选择输入方式</h2>
      
      <div className="grid grid-cols-2 gap-4 mb-6">
        <button
          onClick={() => setInputMethod('text')}
          className={`
            flex items-center justify-center space-x-2 p-6 rounded-xl border-2 transition-all duration-300
            ${inputMethod === 'text' 
              ? 'border-purple-500 bg-purple-500/20 text-purple-300' 
              : 'border-gray-600 bg-gray-800/50 text-gray-400 hover:border-purple-400'
            }
          `}
        >
          <Type className="w-6 h-6" />
          <span className="text-lg font-semibold">文字输入</span>
        </button>
        
        <button
          onClick={() => setInputMethod('file')}
          className={`
            flex items-center justify-center space-x-2 p-6 rounded-xl border-2 transition-all duration-300
            ${inputMethod === 'file' 
              ? 'border-purple-500 bg-purple-500/20 text-purple-300' 
              : 'border-gray-600 bg-gray-800/50 text-gray-400 hover:border-purple-400'
            }
          `}
        >
          <Upload className="w-6 h-6" />
          <span className="text-lg font-semibold">文档上传</span>
        </button>
      </div>

      {inputMethod === 'text' && (
        <div className="space-y-4">
          <label className="block text-white font-medium mb-2">文章内容</label>
          <textarea
            value={textContent}
            onChange={(e) => setTextContent(e.target.value)}
            placeholder="请输入或粘贴您的文章内容..."
            className="w-full h-64 p-4 bg-gray-800/50 border border-gray-600 rounded-xl text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500 resize-none"
            disabled={isAnalyzing}
          />
          <p className="text-gray-400 text-sm">
            字数统计: {textContent.length} 字
          </p>
        </div>
      )}

      {inputMethod === 'file' && (
        <div className="space-y-4">
          <label className="block text-white font-medium mb-2">上传文档</label>
          <div className="border-2 border-dashed border-gray-600 rounded-xl p-8 text-center hover:border-purple-500 transition-colors">
            <input
              type="file"
              accept=".pdf,.docx,.md"
              onChange={(e) => setFile(e.target.files[0])}
              className="hidden"
              id="file-upload"
              disabled={isAnalyzing}
            />
            <label
              htmlFor="file-upload"
              className="cursor-pointer flex flex-col items-center space-y-4"
            >
              <FileText className="w-16 h-16 text-gray-400" />
              <div>
                <p className="text-white font-medium">点击上传文档</p>
                <p className="text-gray-400 text-sm mt-1">支持 PDF、Word、Markdown 格式</p>
              </div>
            </label>
            {file && (
              <div className="mt-4 p-3 bg-purple-500/20 rounded-lg">
                <p className="text-purple-300 font-medium">{file.name}</p>
                <p className="text-gray-400 text-sm">{(file.size / 1024).toFixed(2)} KB</p>
              </div>
            )}
          </div>
        </div>
      )}

      <ModelConfig
        config={modelConfig}
        onChange={setModelConfig}
        disabled={isAnalyzing}
      />

      <button
        onClick={handleAnalyze}
        disabled={isDisabled}
        className={`
          w-full py-4 rounded-xl font-bold text-lg transition-all duration-300
          ${isDisabled 
            ? 'bg-gray-600 text-gray-400 cursor-not-allowed' 
            : 'bg-gradient-to-r from-purple-600 to-pink-600 text-white hover:from-purple-700 hover:to-pink-700 shadow-lg hover:shadow-xl transform hover:scale-[1.02]'
          }
        `}
      >
        {isAnalyzing ? '分析中...' : '开始分析'}
      </button>
    </div>
  )
}
