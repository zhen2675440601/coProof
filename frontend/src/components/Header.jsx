import { BookOpen } from 'lucide-react'

export default function Header() {
  return (
    <header className="py-6 px-4">
      <div className="container mx-auto max-w-6xl flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="bg-purple-600 p-2 rounded-lg">
            <BookOpen className="w-8 h-8 text-white" />
          </div>
          <div>
            <h1 className="text-3xl font-bold text-white">措文</h1>
            <p className="text-purple-300 text-sm">CoProof - 中文文章分析工具</p>
          </div>
        </div>
      </div>
    </header>
  )
}
