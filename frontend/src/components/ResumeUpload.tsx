import { useState, useCallback } from 'react'
import {
  Box,
  Button,
  Typography,
  Paper,
  CircularProgress,
  Alert,
  useTheme,
  alpha,
} from '@mui/material'
import CloudUploadIcon from '@mui/icons-material/CloudUpload'
import InsertDriveFileIcon from '@mui/icons-material/InsertDriveFile'
import DeleteIcon from '@mui/icons-material/Delete'
import CheckCircleIcon from '@mui/icons-material/CheckCircle'
import axios from 'axios'

interface ResumeUploadProps {
  onMatchResults: (results: any) => void
}

const ResumeUpload: React.FC<ResumeUploadProps> = ({ onMatchResults }) => {
  const theme = useTheme()
  const [file, setFile] = useState<File | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [dragActive, setDragActive] = useState(false)

  const handleDrag = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true)
    } else if (e.type === "dragleave") {
      setDragActive(false)
    }
  }, [])

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const droppedFile = e.dataTransfer.files[0]
      if (droppedFile.type === 'application/pdf') {
        setFile(droppedFile)
        setError(null)
      } else {
        setError('Please upload a PDF file')
      }
    }
  }, [])

  const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    if (event.target.files && event.target.files[0]) {
      setFile(event.target.files[0])
      setError(null)
    }
  }

  const handleRemoveFile = () => {
    setFile(null)
    setError(null)
  }

  const handleUpload = async () => {
    if (!file) {
      setError('Please select a file first')
      return
    }

    setLoading(true)
    setError(null)

    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await axios.post('http://localhost:5000/api/upload-resume', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })
      onMatchResults(response.data)
    } catch (err: any) {
      setError(err.response?.data?.error || 'An error occurred while processing the resume')
    } finally {
      setLoading(false)
    }
  }

  return (
    <Paper 
      elevation={3} 
      sx={{ 
        p: 4,
        mb: 3,
        background: theme.palette.background.paper,
        borderRadius: 2,
      }}
    >
      <Typography 
        variant="h5" 
        gutterBottom
        sx={{
          fontWeight: 600,
          color: theme.palette.primary.main,
          textAlign: 'center',
          mb: 3
        }}
      >
        Upload Your Resume
      </Typography>

      <Box
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        sx={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 2,
          position: 'relative',
        }}
      >
        {!file ? (
          <Box
            sx={{
              border: '2px dashed',
              borderColor: dragActive ? theme.palette.primary.main : theme.palette.grey[300],
              borderRadius: 2,
              p: 4,
              width: '100%',
              textAlign: 'center',
              backgroundColor: dragActive 
                ? alpha(theme.palette.primary.main, 0.05)
                : theme.palette.grey[50],
              transition: 'all 0.2s ease',
              cursor: 'pointer',
              '&:hover': {
                borderColor: theme.palette.primary.main,
                backgroundColor: alpha(theme.palette.primary.main, 0.05),
              }
            }}
          >
            <input
              accept=".pdf"
              style={{ display: 'none' }}
              id="resume-file"
              type="file"
              onChange={handleFileChange}
            />
            <label htmlFor="resume-file" style={{ width: '100%', cursor: 'pointer' }}>
              <CloudUploadIcon 
                sx={{ 
                  fontSize: 48, 
                  color: dragActive ? theme.palette.primary.main : theme.palette.grey[400],
                  mb: 2
                }} 
              />
              <Typography variant="h6" gutterBottom color="textSecondary">
                Drag & Drop your resume here
              </Typography>
              <Typography variant="body2" color="textSecondary">
                or click to browse (PDF only)
              </Typography>
            </label>
          </Box>
        ) : (
          <Box
            sx={{
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              gap: 2,
              width: '100%',
              p: 3,
              border: '1px solid',
              borderColor: theme.palette.success.light,
              borderRadius: 2,
              backgroundColor: alpha(theme.palette.success.main, 0.05),
            }}
          >
            <CheckCircleIcon sx={{ color: theme.palette.success.main, fontSize: 40 }} />
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <InsertDriveFileIcon sx={{ color: theme.palette.grey[700] }} />
              <Typography variant="body1" color="textPrimary">
                {file.name}
              </Typography>
              <Button
                size="small"
                startIcon={<DeleteIcon />}
                onClick={handleRemoveFile}
                sx={{ ml: 2 }}
                color="error"
              >
                Remove
              </Button>
            </Box>
          </Box>
        )}

        {error && (
          <Alert 
            severity="error" 
            sx={{ 
              width: '100%',
              mt: 2 
            }}
          >
            {error}
          </Alert>
        )}

        <Button
          variant="contained"
          onClick={handleUpload}
          disabled={!file || loading}
          sx={{
            mt: 3,
            py: 1.5,
            px: 4,
            borderRadius: 2,
            textTransform: 'none',
            fontSize: '1.1rem',
            fontWeight: 500,
            boxShadow: 2,
            '&:hover': {
              boxShadow: 4,
            }
          }}
        >
          {loading ? (
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
              <CircularProgress size={24} color="inherit" />
              <span>Processing...</span>
            </Box>
          ) : (
            'Analyze Resume'
          )}
        </Button>
      </Box>
    </Paper>
  )
}

export default ResumeUpload