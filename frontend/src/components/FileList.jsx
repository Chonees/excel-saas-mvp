import React, { useState } from 'react'
import axios from 'axios'
import { useAuth } from '../context/AuthContext'
import toast from 'react-hot-toast'
import { format } from 'date-fns'
import { 
  FileSpreadsheet, 
  Trash2, 
  RefreshCw, 
  AlertCircle, 
  CheckCircle,
  Clock,
  Brain,
  Download,
  Eye
} from 'lucide-react'

const FileList = ({ files, loading, onFileDeleted, onDeleteAllFiles, onRefresh }) => {
  const [deleting, setDeleting] = useState({})
  const [selectedFile, setSelectedFile] = useState(null)
  const { API_URL } = useAuth()

  const handleDelete = async (fileId) => {
    if (!window.confirm('Are you sure you want to delete this file?')) return
    
    setDeleting(prev => ({ ...prev, [fileId]: true }))
    
    try {
      await axios.delete(`${API_URL}/api/files/${fileId}`)
      toast.success('File deleted successfully')
      onFileDeleted(fileId)
    } catch (error) {
      toast.error('Failed to delete file')
    } finally {
      setDeleting(prev => ({ ...prev, [fileId]: false }))
    }
  }

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="h-5 w-5 text-green-500" />
      case 'processing':
        return <Clock className="h-5 w-5 text-yellow-500 animate-spin" />
      case 'error':
        return <AlertCircle className="h-5 w-5 text-red-500" />
      default:
        return <Clock className="h-5 w-5 text-gray-500" />
    }
  }

  const getStatusColor = (status) => {
    switch (status) {
      case 'completed':
        return 'bg-green-100 text-green-800'
      case 'processing':
        return 'bg-yellow-100 text-yellow-800'
      case 'error':
        return 'bg-red-100 text-red-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  if (loading) {
    return (
      <div className="p-8 text-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
        <p className="mt-4 text-gray-600">Loading files...</p>
      </div>
    )
  }

  if (files.length === 0) {
    return (
      <div className="p-8 text-center">
        <FileSpreadsheet className="mx-auto h-12 w-12 text-gray-400" />
        <h3 className="mt-2 text-sm font-medium text-gray-900">No files</h3>
        <p className="mt-1 text-sm text-gray-500">Get started by uploading an Excel file.</p>
      </div>
    )
  }

  return (
    <div className="p-6">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-lg font-medium text-gray-900">Your Files</h2>
        <div className="flex space-x-3">
          {files.length > 0 && (
            <button
              onClick={onDeleteAllFiles}
              className="inline-flex items-center px-3 py-2 border border-red-300 shadow-sm text-sm leading-4 font-medium rounded-md text-red-700 bg-white hover:bg-red-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500"
            >
              <Trash2 className="h-4 w-4 mr-2" />
              Eliminar Todos
            </button>
          )}
          <button
            onClick={onRefresh}
            className="inline-flex items-center px-3 py-2 border border-gray-300 shadow-sm text-sm leading-4 font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
          >
            <RefreshCw className="h-4 w-4 mr-2" />
            Refresh
          </button>
        </div>
      </div>

      <div className="overflow-hidden shadow ring-1 ring-black ring-opacity-5 md:rounded-lg">
        <table className="min-w-full divide-y divide-gray-300">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                File
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Status
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Size
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Predictions
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Uploaded
              </th>
              <th className="relative px-6 py-3">
                <span className="sr-only">Actions</span>
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {files.map((file) => (
              <tr key={file.id} className="hover:bg-gray-50">
                <td className="px-6 py-4 whitespace-nowrap">
                  <div className="flex items-center">
                    <FileSpreadsheet className="h-5 w-5 text-blue-600 mr-3" />
                    <div>
                      <div className="text-sm font-medium text-gray-900">
                        {file.original_name}
                      </div>
                      {file.sheets_count && (
                        <div className="text-xs text-gray-500">
                          {file.sheets_count} sheets, {file.rows_count} rows
                        </div>
                      )}
                    </div>
                  </div>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <div className="flex items-center">
                    {getStatusIcon(file.status)}
                    <span className={`ml-2 px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${getStatusColor(file.status)}`}>
                      {file.status}
                    </span>
                  </div>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {file.file_size ? `${(file.file_size / 1024).toFixed(1)} KB` : '-'}
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  {file.predictions && file.predictions.length > 0 ? (
                    <div className="flex items-center text-sm">
                      <Brain className="h-4 w-4 text-purple-500 mr-1" />
                      <span className="text-gray-900">{file.predictions.length}</span>
                      <button
                        onClick={() => setSelectedFile(file)}
                        className="ml-2 text-blue-600 hover:text-blue-900"
                      >
                        <Eye className="h-4 w-4" />
                      </button>
                    </div>
                  ) : (
                    <span className="text-sm text-gray-500">-</span>
                  )}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {format(new Date(file.created_at), 'MMM d, yyyy HH:mm')}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                  <button
                    onClick={() => handleDelete(file.id)}
                    disabled={deleting[file.id]}
                    className="text-red-600 hover:text-red-900 disabled:opacity-50"
                  >
                    {deleting[file.id] ? (
                      <RefreshCw className="h-4 w-4 animate-spin" />
                    ) : (
                      <Trash2 className="h-4 w-4" />
                    )}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Predictions Modal */}
      {selectedFile && (
        <div className="fixed inset-0 bg-gray-500 bg-opacity-75 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg max-w-2xl w-full max-h-[80vh] overflow-hidden">
            <div className="px-6 py-4 border-b">
              <h3 className="text-lg font-medium text-gray-900">
                Predictions for {selectedFile.original_name}
              </h3>
            </div>
            <div className="px-6 py-4 overflow-y-auto max-h-[60vh]">
              {selectedFile.predictions && selectedFile.predictions.length > 0 ? (
                <div className="space-y-4">
                  {selectedFile.predictions.map((pred, idx) => (
                    <div key={idx} className="border rounded-lg p-4 bg-gray-50">
                      <div className="flex justify-between items-start">
                        <div>
                          <p className="text-sm font-medium text-gray-900">
                            {pred.type}
                          </p>
                          <p className="text-lg font-semibold text-blue-600 mt-1">
                            {pred.value}
                          </p>
                        </div>
                        {pred.confidence && (
                          <div className="text-right">
                            <p className="text-xs text-gray-500">Confidence</p>
                            <p className="text-sm font-medium text-gray-900">
                              {(pred.confidence * 100).toFixed(1)}%
                            </p>
                          </div>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-gray-500">No predictions available</p>
              )}
            </div>
            <div className="px-6 py-4 border-t">
              <button
                onClick={() => setSelectedFile(null)}
                className="w-full px-4 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default FileList
