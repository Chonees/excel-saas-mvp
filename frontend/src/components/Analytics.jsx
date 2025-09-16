import React, { useMemo } from 'react'
import { 
  BarChart, 
  Bar, 
  LineChart, 
  Line, 
  PieChart, 
  Pie, 
  Cell,
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  Legend,
  ResponsiveContainer 
} from 'recharts'
import { format, startOfDay } from 'date-fns'
import { TrendingUp, FileSpreadsheet, Brain, AlertTriangle } from 'lucide-react'

const Analytics = ({ files }) => {
  // Process data for charts
  const chartData = useMemo(() => {
    // Files by status
    const statusCounts = files.reduce((acc, file) => {
      acc[file.status] = (acc[file.status] || 0) + 1
      return acc
    }, {})
    
    const statusData = Object.entries(statusCounts).map(([status, count]) => ({
      name: status.charAt(0).toUpperCase() + status.slice(1),
      value: count
    }))

    // Files over time
    const filesByDate = files.reduce((acc, file) => {
      const date = format(startOfDay(new Date(file.created_at)), 'MMM dd')
      acc[date] = (acc[date] || 0) + 1
      return acc
    }, {})
    
    const timeData = Object.entries(filesByDate).map(([date, count]) => ({
      date,
      files: count
    }))

    // Prediction types
    const predictionTypes = {}
    files.forEach(file => {
      if (file.predictions) {
        file.predictions.forEach(pred => {
          predictionTypes[pred.type] = (predictionTypes[pred.type] || 0) + 1
        })
      }
    })
    
    const predictionData = Object.entries(predictionTypes).map(([type, count]) => ({
      type: type.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()),
      count
    }))

    // File sizes distribution
    const sizeRanges = {
      'Small (< 100KB)': 0,
      'Medium (100KB - 1MB)': 0,
      'Large (> 1MB)': 0
    }
    
    files.forEach(file => {
      if (file.file_size) {
        const sizeInKB = file.file_size / 1024
        if (sizeInKB < 100) sizeRanges['Small (< 100KB)']++
        else if (sizeInKB < 1024) sizeRanges['Medium (100KB - 1MB)']++
        else sizeRanges['Large (> 1MB)']++
      }
    })
    
    const sizeData = Object.entries(sizeRanges).map(([range, count]) => ({
      name: range,
      value: count
    }))

    return {
      statusData,
      timeData,
      predictionData,
      sizeData
    }
  }, [files])

  const COLORS = ['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6']

  if (files.length === 0) {
    return (
      <div className="p-8 text-center">
        <TrendingUp className="mx-auto h-12 w-12 text-gray-400" />
        <h3 className="mt-2 text-sm font-medium text-gray-900">No data to analyze</h3>
        <p className="mt-1 text-sm text-gray-500">Upload files to see analytics.</p>
      </div>
    )
  }

  return (
    <div className="p-6">
      <div className="mb-6">
        <h2 className="text-lg font-medium text-gray-900">Analytics Dashboard</h2>
        <p className="text-sm text-gray-500">Insights from your Excel file processing</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Status Distribution */}
        <div className="bg-white p-6 rounded-lg border">
          <h3 className="text-sm font-medium text-gray-900 mb-4 flex items-center">
            <FileSpreadsheet className="h-4 w-4 mr-2 text-blue-600" />
            File Status Distribution
          </h3>
          {chartData.statusData.length > 0 ? (
            <ResponsiveContainer width="100%" height={250}>
              <PieChart>
                <Pie
                  data={chartData.statusData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {chartData.statusData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-sm text-gray-500 text-center py-8">No data available</p>
          )}
        </div>

        {/* Files Over Time */}
        <div className="bg-white p-6 rounded-lg border">
          <h3 className="text-sm font-medium text-gray-900 mb-4 flex items-center">
            <TrendingUp className="h-4 w-4 mr-2 text-green-600" />
            Files Uploaded Over Time
          </h3>
          {chartData.timeData.length > 0 ? (
            <ResponsiveContainer width="100%" height={250}>
              <LineChart data={chartData.timeData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Line 
                  type="monotone" 
                  dataKey="files" 
                  stroke="#3B82F6" 
                  strokeWidth={2}
                  dot={{ fill: '#3B82F6' }}
                />
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-sm text-gray-500 text-center py-8">No data available</p>
          )}
        </div>

        {/* Prediction Types */}
        <div className="bg-white p-6 rounded-lg border">
          <h3 className="text-sm font-medium text-gray-900 mb-4 flex items-center">
            <Brain className="h-4 w-4 mr-2 text-purple-600" />
            Prediction Types
          </h3>
          {chartData.predictionData.length > 0 ? (
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={chartData.predictionData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="type" angle={-45} textAnchor="end" height={100} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="#8B5CF6" />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-sm text-gray-500 text-center py-8">No predictions yet</p>
          )}
        </div>

        {/* File Size Distribution */}
        <div className="bg-white p-6 rounded-lg border">
          <h3 className="text-sm font-medium text-gray-900 mb-4 flex items-center">
            <AlertTriangle className="h-4 w-4 mr-2 text-yellow-600" />
            File Size Distribution
          </h3>
          {chartData.sizeData.some(d => d.value > 0) ? (
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={chartData.sizeData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" angle={-20} textAnchor="end" height={80} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill="#F59E0B" />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-sm text-gray-500 text-center py-8">No data available</p>
          )}
        </div>
      </div>

      {/* Summary Statistics */}
      <div className="mt-6 grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-gradient-to-r from-blue-500 to-blue-600 rounded-lg p-4 text-white">
          <p className="text-sm opacity-90">Total Files</p>
          <p className="text-2xl font-bold">{files.length}</p>
        </div>
        
        <div className="bg-gradient-to-r from-green-500 to-green-600 rounded-lg p-4 text-white">
          <p className="text-sm opacity-90">Success Rate</p>
          <p className="text-2xl font-bold">
            {files.length > 0 
              ? `${((files.filter(f => f.status === 'completed').length / files.length) * 100).toFixed(1)}%`
              : '0%'
            }
          </p>
        </div>
        
        <div className="bg-gradient-to-r from-purple-500 to-purple-600 rounded-lg p-4 text-white">
          <p className="text-sm opacity-90">Total Predictions</p>
          <p className="text-2xl font-bold">
            {files.reduce((acc, file) => acc + (file.predictions?.length || 0), 0)}
          </p>
        </div>
        
        <div className="bg-gradient-to-r from-yellow-500 to-yellow-600 rounded-lg p-4 text-white">
          <p className="text-sm opacity-90">Avg File Size</p>
          <p className="text-2xl font-bold">
            {files.length > 0 && files.some(f => f.file_size)
              ? `${(files.reduce((acc, f) => acc + (f.file_size || 0), 0) / files.filter(f => f.file_size).length / 1024).toFixed(1)} KB`
              : '0 KB'
            }
          </p>
        </div>
      </div>
    </div>
  )
}

export default Analytics
