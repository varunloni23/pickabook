'use client'

import { useState } from 'react'
import ImageUploader from '@/components/ImageUploader'
import ResultDisplay from '@/components/ResultDisplay'

export default function Home() {
  const [childPhoto, setChildPhoto] = useState<File | null>(null)
  const [illustration, setIllustration] = useState<File | null>(null)
  const [result, setResult] = useState<string | null>(null)
  const [isProcessing, setIsProcessing] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handlePersonalize = async () => {
    if (!childPhoto || !illustration) {
      setError('Please upload both a child photo and an illustration')
      return
    }

    setIsProcessing(true)
    setError(null)

    const formData = new FormData()
    formData.append('child_photo', childPhoto)
    formData.append('illustration', illustration)

    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      const response = await fetch(`${apiUrl}/api/personalize`, {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'Failed to personalize image')
      }

      const blob = await response.blob()
      const imageUrl = URL.createObjectURL(blob)
      setResult(imageUrl)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      console.error('Personalization error:', err)
    } finally {
      setIsProcessing(false)
    }
  }

  const handleReset = () => {
    setChildPhoto(null)
    setIllustration(null)
    setResult(null)
    setError(null)
  }

  return (
    <main className="min-h-screen bg-gradient-to-br from-purple-50 to-blue-50 py-12 px-4">
      <div className="max-w-6xl mx-auto">
        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold text-gray-800 mb-4">
            ✨ Photo Personalizer
          </h1>
          <p className="text-xl text-gray-600">
            Transform illustrations with AI-powered personalization
          </p>
        </div>

        {!result ? (
          <div className="bg-white rounded-2xl shadow-xl p-8">
            <div className="grid md:grid-cols-2 gap-8 mb-8">
              <ImageUploader
                title="1️⃣ Upload Child's Photo"
                description="Upload a clear photo of the child's face"
                onFileSelect={setChildPhoto}
                selectedFile={childPhoto}
                accept="image/*"
              />
              <ImageUploader
                title="2️⃣ Upload Illustration"
                description="Upload the illustration to personalize"
                onFileSelect={setIllustration}
                selectedFile={illustration}
                accept="image/*"
              />
            </div>

            {error && (
              <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg">
                <p className="text-red-600 text-center">{error}</p>
              </div>
            )}

            <div className="flex justify-center">
              <button
                onClick={handlePersonalize}
                disabled={isProcessing || !childPhoto || !illustration}
                className={`px-8 py-4 rounded-full text-white font-semibold text-lg transition-all transform hover:scale-105 ${
                  isProcessing || !childPhoto || !illustration
                    ? 'bg-gray-400 cursor-not-allowed'
                    : 'bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700 shadow-lg'
                }`}
              >
                {isProcessing ? (
                  <span className="flex items-center">
                    <svg
                      className="animate-spin -ml-1 mr-3 h-5 w-5 text-white"
                      xmlns="http://www.w3.org/2000/svg"
                      fill="none"
                      viewBox="0 0 24 24"
                    >
                      <circle
                        className="opacity-25"
                        cx="12"
                        cy="12"
                        r="10"
                        stroke="currentColor"
                        strokeWidth="4"
                      ></circle>
                      <path
                        className="opacity-75"
                        fill="currentColor"
                        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                      ></path>
                    </svg>
                    Processing...
                  </span>
                ) : (
                  '🎨 Personalize Now'
                )}
              </button>
            </div>
          </div>
        ) : (
          <ResultDisplay
            resultImage={result}
            onReset={handleReset}
          />
        )}
      </div>
    </main>
  )
}
