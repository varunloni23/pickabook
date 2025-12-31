'use client'

interface ResultDisplayProps {
  resultImage: string
  onReset: () => void
}

export default function ResultDisplay({ resultImage, onReset }: ResultDisplayProps) {
  const handleDownload = () => {
    const link = document.createElement('a')
    link.href = resultImage
    link.download = `personalized-${Date.now()}.png`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  return (
    <div className="bg-white rounded-2xl shadow-xl p-8">
      <div className="text-center mb-6">
        <h2 className="text-3xl font-bold text-gray-800 mb-2">
          🎉 Your Personalized Illustration
        </h2>
        <p className="text-gray-600">
          Here's your AI-generated personalized illustration!
        </p>
      </div>

      <div className="max-w-3xl mx-auto mb-8">
        <div className="rounded-xl overflow-hidden border-4 border-purple-500 shadow-2xl">
          <img
            src={resultImage}
            alt="Personalized result"
            className="w-full h-auto"
          />
        </div>
      </div>

      <div className="flex justify-center gap-4">
        <button
          onClick={handleDownload}
          className="px-8 py-4 bg-green-600 text-white rounded-full font-semibold text-lg hover:bg-green-700 transition-all transform hover:scale-105 shadow-lg flex items-center gap-2"
        >
          <svg
            className="w-6 h-6"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"
            />
          </svg>
          Download Image
        </button>
        <button
          onClick={onReset}
          className="px-8 py-4 bg-gray-600 text-white rounded-full font-semibold text-lg hover:bg-gray-700 transition-all transform hover:scale-105 shadow-lg flex items-center gap-2"
        >
          <svg
            className="w-6 h-6"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"
            />
          </svg>
          Create Another
        </button>
      </div>
    </div>
  )
}
