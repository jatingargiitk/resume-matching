import { useState } from 'react'
import {
  Container,
  Grid,
  Box,
  useTheme,
} from '@mui/material'
import ResumeUpload from './components/ResumeUpload'
import JobMatches from './components/JobMatches'

function App() {
  const theme = useTheme()
  const [matchResults, setMatchResults] = useState<any>(null)

  const handleMatchResults = (results: any) => {
    setMatchResults(results)
  }

  if (!matchResults) {
    // Initial state with centered upload component
    return (
      <Box
        sx={{
          width: '100vw',
          height: '100vh',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          backgroundColor: theme.palette.grey[50],
          position: 'fixed',
          top: 0,
          left: 0,
        }}
      >
        <Box sx={{ width: '100%', maxWidth: '500px', mx: 2 }}>
          <ResumeUpload onMatchResults={handleMatchResults} />
        </Box>
      </Box>
    )
  }

  // Results state with fixed side-by-side layout
  return (
    <Box
      sx={{
        width: '100vw',
        height: '100vh',
        backgroundColor: theme.palette.grey[50],
        overflow: 'hidden', // Prevent scrolling of main container
        display: 'flex', // Use flexbox for side-by-side
      }}
    >
      {/* Left side - Fixed width for upload */}
      <Box
        sx={{
          width: '400px', // Fixed width
          height: '100%',
          p: 3,
          borderRight: `1px solid ${theme.palette.divider}`,
          backgroundColor: theme.palette.background.paper,
        }}
      >
        <ResumeUpload onMatchResults={handleMatchResults} />
      </Box>

      {/* Right side - Flexible width for results */}
      <Box
        sx={{
          flex: 1, // Take remaining width
          height: '100%',
          p: 3,
          overflowY: 'auto', // Enable scrolling for results
        }}
      >
        <JobMatches matches={matchResults.matches} />
      </Box>
    </Box>
  )
}

export default App