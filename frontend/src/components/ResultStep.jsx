import { useState } from 'react'
import { ArrowLeft, Copy, Check, FileText, AlertCircle } from 'lucide-react'

export default function ResultStep({ data, onReset }) {
  const [currentPage, setCurrentPage] = useState(0)
  const [copied, setCopied] = useState(false)
  const [selectedError, setSelectedError] = useState(null)

  const currentPageData = data.pages[currentPage]

  const handleCopy = async () => {
    const text = data.suggestions.join('\n')
    await navigator.clipboard.writeText(text)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const renderHighlightedText = (content, errors) => {
    if (!errors || errors.length === 0) {
      return <p className="text-white whitespace-pre-wrap">{content}</p>
    }

    const sortedErrors = [...errors].sort((a, b) => b.position - a.position)
    let result = content

    sortedErrors.forEach((error) => {
      const start = error.position
      const end = start + error.length
      const original = result.substring(start, end)

      const colorClass = {
        grammar: 'bg-blue-500/30 text-blue-200',
        punctuation: 'bg-green-500/30 text-green-200',
        typo: 'bg-red-500/30 text-red-200',
        paragraph: 'bg-purple-500/30 text-purple-200'
      }[error.error_type]

      const highlighted = `<span class="${colorClass} px-1 rounded cursor-pointer hover:opacity-80" data-error='${JSON.stringify(error)}'>${original}</span>`
      result = result.substring(0, start) + highlighted + result.substring(end)
    })

    return (
      <div 
        className="text-white whitespace-pre-wrap leading-relaxed"
        dangerouslySetInnerHTML={{ __html: result }}
        onClick={(e) => {
          const errorSpan = e.target.closest('[data-error]')
          if (errorSpan) {
            setSelectedError(JSON.parse(errorSpan.dataset.error))
          }
        }}
      />
    )
  }

  const errorTypeLabels = {
    grammar: '语法错误',
    punctuation: '标点错误',
    typo: '错别字',
    paragraph: '分段优化'
  }

  const errorTypeColors = {
    grammar: 'text-blue-400',
    punctuation: 'text-green-400',
    typo: 'text-red-400',
    paragraph: 'text-purple-400'
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <button
          onClick={onReset}
          className="flex items-center space-x-2 text-purple-400 hover:text-purple-300 transition-colors"
        >
          <ArrowLeft className="w-5 h-5" />
          <span>返回重新分析</span>
        </button>

        <button
          onClick={handleCopy}
          className="flex items-center space-x-2 px-4 py-2 bg-purple-600 hover:bg-purple-700 text-white rounded-lg transition-colors"
        >
          {copied ? <Check className="w-4 h-4" /> : <Copy className="w-4 h-4" />}
          <span>{copied ? '已复制' : '复制修改建议'}</span>
        </button>
      </div>

      <div className="grid grid-cols-4 gap-4">
        <StatCard
          label="语法错误"
          value={data.error_statistics.grammar}
          color="blue"
        />
        <StatCard
          label="标点错误"
          value={data.error_statistics.punctuation}
          color="green"
        />
        <StatCard
          label="错别字"
          value={data.error_statistics.typo}
          color="red"
        />
        <StatCard
          label="分段优化"
          value={data.error_statistics.paragraph}
          color="purple"
        />
      </div>

      {data.total_pages > 1 && (
        <div className="flex items-center justify-center space-x-4">
          <button
            onClick={() => setCurrentPage(Math.max(0, currentPage - 1))}
            disabled={currentPage === 0}
            className="px-4 py-2 bg-gray-700 hover:bg-gray-600 disabled:bg-gray-800 disabled:text-gray-500 text-white rounded-lg transition-colors"
          >
            上一页
          </button>
          <span className="text-white">
            第 {currentPage + 1} 页 / 共 {data.total_pages} 页
          </span>
          <button
            onClick={() => setCurrentPage(Math.min(data.total_pages - 1, currentPage + 1))}
            disabled={currentPage === data.total_pages - 1}
            className="px-4 py-2 bg-gray-700 hover:bg-gray-600 disabled:bg-gray-800 disabled:text-gray-500 text-white rounded-lg transition-colors"
          >
            下一页
          </button>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="space-y-4">
          <h3 className="text-xl font-bold text-white flex items-center space-x-2">
            <FileText className="w-5 h-5" />
            <span>原文展示</span>
          </h3>

          <div className="bg-gray-800/50 rounded-xl p-6 border border-gray-700 min-h-[400px]">
            {renderHighlightedText(currentPageData.content, currentPageData.errors)}
          </div>

          <div className="flex flex-wrap gap-4 text-sm">
            <div className="flex items-center space-x-2">
              <span className="w-4 h-4 bg-blue-500 rounded"></span>
              <span className="text-gray-300">语法错误</span>
            </div>
            <div className="flex items-center space-x-2">
              <span className="w-4 h-4 bg-green-500 rounded"></span>
              <span className="text-gray-300">标点错误</span>
            </div>
            <div className="flex items-center space-x-2">
              <span className="w-4 h-4 bg-red-500 rounded"></span>
              <span className="text-gray-300">错别字</span>
            </div>
            <div className="flex items-center space-x-2">
              <span className="w-4 h-4 bg-purple-500 rounded"></span>
              <span className="text-gray-300">分段优化</span>
            </div>
          </div>
        </div>

        <div className="space-y-4">
          <h3 className="text-xl font-bold text-white flex items-center space-x-2">
            <AlertCircle className="w-5 h-5" />
            <span>错误详情</span>
          </h3>

          <div className="bg-gray-800/50 rounded-xl p-6 border border-gray-700 min-h-[400px] max-h-[500px] overflow-y-auto">
            {selectedError ? (
              <div className="space-y-4">
                <div className={`text-lg font-bold ${errorTypeColors[selectedError.error_type]}`}>
                  {errorTypeLabels[selectedError.error_type]}
                </div>
                <div className="space-y-2">
                  <div>
                    <span className="text-gray-400">原文：</span>
                    <span className="text-white ml-2">{selectedError.original_text}</span>
                  </div>
                  <div>
                    <span className="text-gray-400">建议：</span>
                    <span className="text-green-400 ml-2">{selectedError.suggestion}</span>
                  </div>
                  <div>
                    <span className="text-gray-400">理由：</span>
                    <span className="text-white ml-2">{selectedError.reason}</span>
                  </div>
                  <div>
                    <span className="text-gray-400">位置：</span>
                    <span className="text-white ml-2">第 {selectedError.page_number} 页，字符 {selectedError.position}</span>
                  </div>
                </div>
              </div>
            ) : currentPageData.errors.length > 0 ? (
              <div className="space-y-3">
                {currentPageData.errors.map((error, index) => (
                  <button
                    key={index}
                    onClick={() => setSelectedError(error)}
                    className={`w-full text-left p-3 rounded-lg border transition-colors ${
                      selectedError === error
                        ? 'border-purple-500 bg-purple-500/20'
                        : 'border-gray-700 bg-gray-700/30 hover:border-gray-600'
                    }`}
                  >
                    <div className={`font-medium ${errorTypeColors[error.error_type]}`}>
                      {errorTypeLabels[error.error_type]}
                    </div>
                    <div className="text-white text-sm mt-1">
                      {error.original_text} → {error.suggestion}
                    </div>
                  </button>
                ))}
              </div>
            ) : (
              <div className="text-center text-gray-400 py-8">
                未发现错误
              </div>
            )}
          </div>
        </div>
      </div>

      <div className="space-y-4">
        <h3 className="text-xl font-bold text-white">修改建议</h3>
        <div className="bg-gray-800/50 rounded-xl p-6 border border-gray-700">
          <ul className="space-y-2">
            {data.suggestions.map((suggestion, index) => (
              <li key={index} className="text-gray-300 flex items-start space-x-2">
                <span className="text-purple-400 mt-1">•</span>
                <span>{suggestion}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  )
}

function StatCard({ label, value, color }) {
  const colorClasses = {
    blue: 'from-blue-600 to-blue-700',
    green: 'from-green-600 to-green-700',
    red: 'from-red-600 to-red-700',
    purple: 'from-purple-600 to-purple-700'
  }

  return (
    <div className={`bg-gradient-to-br ${colorClasses[color]} rounded-xl p-4 text-center`}>
      <div className="text-3xl font-bold text-white">{value}</div>
      <div className="text-white/80 text-sm mt-1">{label}</div>
    </div>
  )
}
