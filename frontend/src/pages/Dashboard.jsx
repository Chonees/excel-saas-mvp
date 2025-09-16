import React, { useState, useEffect } from 'react'
import { useAuth } from '../context/AuthContext'
import FileUpload from '../components/FileUpload'
import FileList from '../components/FileList'
import Analytics from '../components/Analytics'
import Header from '../components/Header'
import axios from 'axios'
import toast from 'react-hot-toast'
import { FileSpreadsheet, Upload, BarChart3, Activity } from 'lucide-react'

const Dashboard = () => {
  const [files, setFiles] = useState([])
  const [loading, setLoading] = useState(true)
  const [activeTab, setActiveTab] = useState('upload')
  const [stats, setStats] = useState({
    totalFiles: 0,
    processedFiles: 0,
    predictions: 0,
    errorRate: 0
  })
  const { API_URL } = useAuth()

  useEffect(() => {
    fetchFiles()
  }, [])

  const fetchFiles = async () => {
    try {
      setLoading(true)
      const response = await axios.get(`${API_URL}/api/files/`)
      setFiles(response.data)
      calculateStats(response.data)
    } catch (error) {
      toast.error('Failed to fetch files')
    } finally {
      setLoading(false)
    }
  }

  const calculateStats = (filesData) => {
    const total = filesData.length
    const processed = filesData.filter(f => f.status === 'completed').length
    const withPredictions = filesData.filter(f => f.predictions && f.predictions.length > 0).length
    const errors = filesData.filter(f => f.status === 'error').length
    
    setStats({
      totalFiles: total,
      processedFiles: processed,
      predictions: withPredictions,
      errorRate: total > 0 ? ((errors / total) * 100).toFixed(1) : 0
    })
  }

  const handleFileUploaded = (newFile) => {
    setFiles([newFile, ...files])
    calculateStats([newFile, ...files])
    toast.success('File uploaded successfully!')
  }

  const handleFileDeleted = (fileId) => {
    const updatedFiles = files.filter(f => f.id !== fileId)
    setFiles(updatedFiles)
    calculateStats(updatedFiles)
  }

  const handleDeleteAllFiles = async () => {
    if (files.length === 0) {
      toast.error('No files to delete')
      return
    }

    if (!window.confirm(`¿Estás seguro de que quieres eliminar todos los ${files.length} archivos? Esta acción no se puede deshacer.`)) {
      return
    }

    try {
      const response = await axios.delete(`${API_URL}/api/files/`)
      setFiles([])
      calculateStats([])
      toast.success(`${response.data.deleted_count} archivos eliminados exitosamente`)
    } catch (error) {
      toast.error('Error al eliminar los archivos')
      console.error('Delete all files error:', error)
    }
  }

  const tabs = [
    { id: 'upload', name: 'Upload', icon: Upload },
    { id: 'files', name: 'Files', icon: FileSpreadsheet },
    { id: 'analytics', name: 'Analytics', icon: BarChart3 }
  ]

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <div className="flex-shrink-0 bg-blue-100 rounded-lg p-3">
                <FileSpreadsheet className="h-6 w-6 text-blue-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">Total Files</p>
                <p className="text-2xl font-semibold text-gray-900">{stats.totalFiles}</p>
              </div>
            </div>
          </div>
          
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <div className="flex-shrink-0 bg-green-100 rounded-lg p-3">
                <Activity className="h-6 w-6 text-green-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">Processed</p>
                <p className="text-2xl font-semibold text-gray-900">{stats.processedFiles}</p>
              </div>
            </div>
          </div>
          
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <div className="flex-shrink-0 bg-purple-100 rounded-lg p-3">
                <BarChart3 className="h-6 w-6 text-purple-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">Predictions</p>
                <p className="text-2xl font-semibold text-gray-900">{stats.predictions}</p>
              </div>
            </div>
          </div>
          
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <div className="flex-shrink-0 bg-red-100 rounded-lg p-3">
                <Activity className="h-6 w-6 text-red-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">Error Rate</p>
                <p className="text-2xl font-semibold text-gray-900">{stats.errorRate}%</p>
              </div>
            </div>
          </div>
        </div>

        {/* Tabs */}
        <div className="border-b border-gray-200 mb-8">
          <nav className="-mb-px flex space-x-8">
            {tabs.map((tab) => {
              const Icon = tab.icon
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`
                    group inline-flex items-center py-4 px-1 border-b-2 font-medium text-sm
                    ${activeTab === tab.id
                      ? 'border-blue-500 text-blue-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                    }
                  `}
                >
                  <Icon className={`
                    -ml-0.5 mr-2 h-5 w-5
                    ${activeTab === tab.id ? 'text-blue-500' : 'text-gray-400 group-hover:text-gray-500'}
                  `} />
                  {tab.name}
                </button>
              )
            })}
          </nav>
        </div>

        {/* Content */}
        <div className="bg-white rounded-lg shadow">
          {activeTab === 'upload' && (
            <FileUpload onFileUploaded={handleFileUploaded} />
          )}
          
          {activeTab === 'files' && (
            <FileList 
              files={files} 
              loading={loading}
              onFileDeleted={handleFileDeleted}
              onDeleteAllFiles={handleDeleteAllFiles}
              onRefresh={fetchFiles}
            />
          )}
          
          {activeTab === 'analytics' && (
            <Analytics files={files} />
          )}
        </div>
      </div>
    </div>
  )
}

export default Dashboard
