import { useState } from 'react'
import InputStep from './components/InputStep'
import AnalysisStep from './components/AnalysisStep'
import ResultStep from './components/ResultStep'
import Header from './components/Header'

function App() {
  const [currentStep, setCurrentStep] = useState(1)
  const [analysisData, setAnalysisData] = useState(null)
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [inputData, setInputData] = useState(null)

  const handleAnalysisComplete = (data) => {
    setAnalysisData(data)
    setCurrentStep(3)
    setIsAnalyzing(false)
  }

  const handleStartAnalysis = (data) => {
    setInputData(data)
    setCurrentStep(2)
    setIsAnalyzing(true)
  }

  const handleReset = () => {
    setCurrentStep(1)
    setAnalysisData(null)
    setIsAnalyzing(false)
    setInputData(null)
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      <Header />
      
      <div className="container mx-auto px-4 py-8 max-w-6xl">
        <div className="mb-8">
          <div className="flex items-center justify-center space-x-4">
            <StepIndicator
              step={1}
              currentStep={currentStep}
              label="输入"
              onClick={() => !isAnalyzing && currentStep > 1 && setCurrentStep(1)}
            />
            <div className={`h-1 w-16 rounded ${currentStep >= 2 ? 'bg-purple-500' : 'bg-gray-600'}`} />
            <StepIndicator
              step={2}
              currentStep={currentStep}
              label="分析"
              onClick={() => {}}
            />
            <div className={`h-1 w-16 rounded ${currentStep >= 3 ? 'bg-purple-500' : 'bg-gray-600'}`} />
            <StepIndicator
              step={3}
              currentStep={currentStep}
              label="结果"
              onClick={() => currentStep >= 3 && setCurrentStep(3)}
            />
          </div>
        </div>

        <div className="bg-white/10 backdrop-blur-lg rounded-2xl shadow-2xl p-8 border border-white/20">
          {currentStep === 1 && (
            <InputStep
              onStartAnalysis={handleStartAnalysis}
              isAnalyzing={isAnalyzing}
            />
          )}
          
          {currentStep === 2 && inputData && (
            <AnalysisStep
              inputMethod={inputData.inputMethod}
              textContent={inputData.textContent}
              file={inputData.file}
              modelConfig={inputData.modelConfig}
              onComplete={handleAnalysisComplete}
              onError={() => {
                setCurrentStep(1)
                setIsAnalyzing(false)
              }}
            />
          )}
          
          {currentStep === 3 && analysisData && (
            <ResultStep
              data={analysisData}
              onReset={handleReset}
            />
          )}
        </div>
      </div>
    </div>
  )
}

function StepIndicator({ step, currentStep, label, onClick }) {
  const isActive = currentStep === step
  const isCompleted = currentStep > step
  
  return (
    <button
      onClick={onClick}
      disabled={!onClick}
      className={`
        flex items-center justify-center w-12 h-12 rounded-full font-bold text-lg transition-all duration-300
        ${isActive ? 'bg-purple-600 text-white scale-110 shadow-lg' : ''}
        ${isCompleted ? 'bg-green-500 text-white' : ''}
        ${!isActive && !isCompleted ? 'bg-gray-600 text-gray-400' : ''}
        ${onClick && !isActive ? 'hover:scale-105 cursor-pointer' : 'cursor-default'}
      `}
    >
      {isCompleted ? '✓' : step}
      <span className="ml-2 text-sm font-normal">{label}</span>
    </button>
  )
}

export default App
