import { useState, useEffect } from 'react'
import { Settings } from 'lucide-react'

export default function ModelConfig({ config, onChange, disabled }) {
  const [providers, setProviders] = useState([])
  const [showAdvanced, setShowAdvanced] = useState(false)

  useEffect(() => {
    fetchProviders()
  }, [])

  const fetchProviders = async () => {
    try {
      const response = await fetch('/api/models/providers')
      const data = await response.json()
      setProviders(data.providers)
    } catch (error) {
      console.error('Failed to fetch providers:', error)
    }
  }

  const handleProviderChange = (provider) => {
    const defaultModels = {
      openai: 'gpt-4',
      anthropic: 'claude-3-opus-20240229',
      zhipuai: 'glm-4',
      qianfan: 'ERNIE-Bot-4',
      dashscope: 'qwen-max',
      ollama: 'qwen2.5'
    }
    
    onChange({
      ...config,
      provider,
      modelName: defaultModels[provider] || 'default'
    })
  }

  const selectedProvider = providers.find(p => p.value === config.provider)

  return (
    <div className="space-y-4 p-4 bg-gray-800/30 rounded-xl border border-gray-700">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <Settings className="w-5 h-5 text-purple-400" />
          <h3 className="text-white font-semibold">模型配置</h3>
        </div>
        <button
          onClick={() => setShowAdvanced(!showAdvanced)}
          className="text-purple-400 hover:text-purple-300 text-sm"
        >
          {showAdvanced ? '收起' : '高级设置'}
        </button>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-gray-300 text-sm mb-2">模型提供商</label>
          <select
            value={config.provider}
            onChange={(e) => handleProviderChange(e.target.value)}
            disabled={disabled}
            className="w-full p-3 bg-gray-800 border border-gray-600 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-purple-500"
          >
            {providers.map((provider) => (
              <option key={provider.value} value={provider.value}>
                {provider.label}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-gray-300 text-sm mb-2">模型名称</label>
          <input
            type="text"
            value={config.modelName}
            onChange={(e) => onChange({ ...config, modelName: e.target.value })}
            disabled={disabled}
            placeholder="输入模型名称"
            className="w-full p-3 bg-gray-800 border border-gray-600 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500"
          />
        </div>
      </div>

      {showAdvanced && selectedProvider?.requires_api_key && (
        <div className="space-y-4 pt-4 border-t border-gray-700">
          <div>
            <label className="block text-gray-300 text-sm mb-2">API Key</label>
            <input
              type="password"
              value={config.apiKey}
              onChange={(e) => onChange({ ...config, apiKey: e.target.value })}
              disabled={disabled}
              placeholder="输入 API Key"
              className="w-full p-3 bg-gray-800 border border-gray-600 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500"
            />
          </div>

          {config.provider === 'qianfan' ? (
            <div>
              <label className="block text-gray-300 text-sm mb-2">Secret Key</label>
              <input
                type="password"
                value={config.baseUrl}
                onChange={(e) => onChange({ ...config, baseUrl: e.target.value })}
                disabled={disabled}
                placeholder="输入 Secret Key"
                className="w-full p-3 bg-gray-800 border border-gray-600 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500"
              />
            </div>
          ) : (
            <div>
              <label className="block text-gray-300 text-sm mb-2">Base URL (可选)</label>
              <input
                type="text"
                value={config.baseUrl}
                onChange={(e) => onChange({ ...config, baseUrl: e.target.value })}
                disabled={disabled}
                placeholder="输入自定义 Base URL"
                className="w-full p-3 bg-gray-800 border border-gray-600 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500"
              />
            </div>
          )}
        </div>
      )}

      {config.provider === 'ollama' && showAdvanced && (
        <div className="pt-4 border-t border-gray-700">
          <label className="block text-gray-300 text-sm mb-2">Ollama 服务地址</label>
          <input
            type="text"
            value={config.baseUrl || 'http://localhost:11434'}
            onChange={(e) => onChange({ ...config, baseUrl: e.target.value })}
            disabled={disabled}
            placeholder="http://localhost:11434"
            className="w-full p-3 bg-gray-800 border border-gray-600 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500"
          />
        </div>
      )}
    </div>
  )
}
