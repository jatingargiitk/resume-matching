import {
  Box,
  Paper,
  Typography,
  Chip,
  useTheme,
  alpha,
} from '@mui/material'
import WorkIcon from '@mui/icons-material/Work'
import CheckCircleIcon from '@mui/icons-material/CheckCircle'
import ErrorIcon from '@mui/icons-material/Error'

interface JobMatch {
  job_title: string
  match_score: number
  matching_skills: string[]
  skill_gaps: string[]
  explanation: string
}

interface JobMatchesProps {
  matches: JobMatch[]
}

const JobMatches: React.FC<JobMatchesProps> = ({ matches }) => {
  const theme = useTheme()

  const getScoreColor = (score: number) => {
    if (score >= 80) return theme.palette.success.main
    if (score >= 60) return theme.palette.warning.main
    return theme.palette.error.main
  }

  // Sort matches by score in descending order
  const sortedMatches = [...matches].sort((a, b) => b.match_score - a.match_score)

  return (
    <Box>
      <Typography
        variant="h4"
        gutterBottom
        sx={{
          fontWeight: 600,
          color: theme.palette.primary.main,
          mb: 3
        }}
      >
        Matching Jobs
      </Typography>

      <Box sx={{ display: 'flex', flexDirection: 'column', gap: 3 }}>
        {sortedMatches.map((match, index) => (
          <Paper
            key={index}
            elevation={2}
            sx={{
              p: 3,
              borderRadius: 2,
              border: '1px solid',
              borderColor: alpha(getScoreColor(match.match_score), 0.2),
              '&:hover': {
                boxShadow: theme.shadows[4],
                transform: 'translateY(-2px)',
                transition: 'all 0.2s ease'
              }
            }}
          >
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 2 }}>
              <Box>
                <Typography variant="h5" gutterBottom sx={{ fontWeight: 500, color: theme.palette.text.primary }}>
                  {match.job_title}
                </Typography>
              </Box>
              <Box
                sx={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: 1,
                  backgroundColor: alpha(getScoreColor(match.match_score), 0.1),
                  p: 1,
                  borderRadius: 2,
                }}
              >
                <Typography
                  variant="h4"
                  sx={{
                    fontWeight: 600,
                    color: getScoreColor(match.match_score)
                  }}
                >
                  {match.match_score}%
                </Typography>
              </Box>
            </Box>

            <Typography
              variant="body1"
              sx={{
                mb: 2,
                color: theme.palette.text.secondary,
                lineHeight: 1.6
              }}
            >
              {match.explanation}
            </Typography>

            <Box sx={{ mb: 2 }}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                <CheckCircleIcon sx={{ color: theme.palette.success.main }} />
                <Typography variant="subtitle1" sx={{ fontWeight: 500 }}>
                  Matching Skills
                </Typography>
              </Box>
              <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                {match.matching_skills.map((skill, i) => (
                  <Chip
                    key={i}
                    label={skill}
                    size="small"
                    sx={{
                      backgroundColor: alpha(theme.palette.success.main, 0.1),
                      color: theme.palette.success.dark,
                      fontWeight: 500
                    }}
                  />
                ))}
              </Box>
            </Box>

            {match.skill_gaps.length > 0 && (
              <Box>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                  <ErrorIcon sx={{ color: theme.palette.warning.main }} />
                  <Typography variant="subtitle1" sx={{ fontWeight: 500 }}>
                    Skills to Develop
                  </Typography>
                </Box>
                <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                  {match.skill_gaps.map((skill, i) => (
                    <Chip
                      key={i}
                      label={skill}
                      size="small"
                      sx={{
                        backgroundColor: alpha(theme.palette.warning.main, 0.1),
                        color: theme.palette.warning.dark,
                        fontWeight: 500
                      }}
                    />
                  ))}
                </Box>
              </Box>
            )}
          </Paper>
        ))}
      </Box>
    </Box>
  )
}

export default JobMatches