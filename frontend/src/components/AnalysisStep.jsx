import { useState, useEffect } from 'react'
import { Loader2, CheckCircle, AlertCircle } from 'lucide-react'

export default function AnalysisStep({ inputMethod, textContent, file, modelConfig, onComplete, onError }) {
  const [progress, setProgress] = useState(0)
  const [status, setStatus] = useState('初始化...')
  const [error, setError] = useState(null)

  useEffect(() => {
    performAnalysis()
  }, [])

  const performAnalysis = async () => {
    try {
      setStatus('正在预处理文本...')
      setProgress(10)

      let response
      if (inputMethod === 'text') {
        response = await fetch('/api/analyze/text', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            input_method: inputMethod,
            text: textContent,
            model_config: {
              provider: modelConfig.provider,
              model_name: modelConfig.modelName,
              api_key: modelConfig.apiKey || null,
              base_url: modelConfig.baseUrl || null
            }
          })
        })
      } else if (inputMethod === 'file') {
        const formData = new FormData()
        formData.append('file', file)
        formData.append('model_provider', modelConfig.provider)
        formData.append('model_name', modelConfig.modelName)
        if (modelConfig.apiKey) {
          formData.append('api_key', modelConfig.apiKey)
        }
        if (modelConfig.baseUrl) {
          formData.append('base_url', modelConfig.baseUrl)
        }

        response = await fetch('/api/analyze/file', {
          method: 'POST',
          body: formData
        })
      }

      setStatus('正在分析...')
      setProgress(30)

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || '分析失败')
      }

      setStatus('正在生成报告...')
      setProgress(80)

      const result = await response.json()

      setStatus('分析完成！')
      setProgress(100)

      if (result.success && result.data) {
        onComplete(result.data)
      } else {
        throw new Error(result.message || '分析失败')
      }

    } catch (err) {
      setError(err.message)
      if (onError) {
        onError(err)
      }
    }
  }

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center py-16 space-y-4">
        <AlertCircle className="w-16 h-16 text-red-500" />
        <h3 className="text-2xl font-bold text-white">分析失败</h3>
        <p className="text-gray-400">{error}</p>
      </div>
    )
  }

  return (
    <div className="flex flex-col items-center justify-center py-16 space-y-8">
      <div className="relative">
        <Loader2 className="w-24 h-24 text-purple-500 animate-spin" />
        {progress === 100 && (
          <CheckCircle className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 w-12 h-12 text-green-500" />
        )}
      </div>

      <div className="w-full max-w-md space-y-4">
        <div className="flex justify-between text-sm">
          <span className="text-white font-medium">{status}</span>
          <span className="text-purple-400">{progress}%</span>
        </div>

        <div className="h-3 bg-gray-700 rounded-full overflow-hidden">
          <div
            className="h-full bg-gradient-to-r from-purple-600 to-pink-600 transition-all duration-500 ease-out"
            style={{ width: `${progress}%` }}
          />
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4 w-full max-w-md">
        <div className="bg-gray-800/50 p-4 rounded-lg text-center">
          <div className="text-2xl font-bold text-blue-400">语法</div>
          <div className="text-gray-400 text-sm">分析中...</div>
        </div>
        <div className="bg-gray-800/50 p-4 rounded-lg text-center">
          <div className="text-2xl font-bold text-green-400">标点</div>
          <div className="text-gray-400 text-sm">分析中...</div>
        </div>
        <div className="bg-gray-800/50 p-4 rounded-lg text-center">
          <div className="text-2xl font-bold text-red-400">错字</div>
          <div className="text-gray-400 text-sm">分析中...</div>
        </div>
        <div className="bg-gray-800/50 p-4 rounded-lg text-center">
          <div className="text-2xl font-bold text-purple-300">分段</div>
          <div className="text-gray-400 text-sm">分析中...</div>
        </div>
      </div>

      <div className="text-gray-400 text-sm">
        正在使用 {modelConfig.provider} - {modelConfig.modelName}
      </div>
    </div>
  )
}
