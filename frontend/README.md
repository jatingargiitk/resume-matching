# Resume Matching Frontend

A modern React + TypeScript application built with Vite that provides an intuitive interface for resume matching and job recommendations.

## Features

- Modern, responsive UI built with Material-UI
- Drag-and-drop resume upload
- Real-time job matching results
- Clear visualization of skill matches and gaps
- Adaptive layout for optimal user experience
- TypeScript for enhanced type safety

## Prerequisites

- Node.js 16+
- npm or yarn
- Backend service running

## Quick Start

1. Install dependencies:
```bash
npm install
```

2. Create `.env` file:
```
VITE_API_URL=http://localhost:5000
```

3. Start development server:
```bash
npm run dev
```

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── ResumeUpload.tsx    # Resume upload component
│   │   └── JobMatches.tsx      # Job matches display
│   ├── App.tsx                 # Main application component
│   ├── main.tsx               # Application entry point
│   └── vite-env.d.ts         # TypeScript declarations
├── public/                    # Static assets
├── index.html                # HTML template
├── package.json              # Dependencies and scripts
├── tsconfig.json            # TypeScript configuration
└── vite.config.ts          # Vite configuration
```

## Components

### ResumeUpload
- Handles file selection and upload
- Supports drag-and-drop
- Provides visual feedback for upload states
- Validates file types
- Centers in viewport when no results are shown

### JobMatches
- Displays job matching results
- Sorts matches by score (highest first)
- Shows matching skills and gaps
- Provides detailed match explanations
- Adapts layout based on screen size

## User Interface

The application features an adaptive layout:

1. **Initial State**:
   - Resume upload component centered vertically and horizontally
   - Clean, focused interface for file selection

2. **Results State**:
   - Left panel (400px): Resume upload component
   - Right panel (flex): Job matches
   - Vertical scrolling for both panels
   - Clear visual hierarchy for match information

## API Integration

The frontend communicates with the backend through a single endpoint:

### Upload and Process Resume
```typescript
POST /api/upload-resume
Content-Type: multipart/form-data
Body: FormData with 'file' field

Response: {
    success: boolean,
    matches: Array<{
        job_title: string,
        match_score: number,
        matching_skills: string[],
        skill_gaps: string[],
        explanation: string
    }>
}
```

## Styling

- Material-UI v5 components
- Custom theme configuration
- Responsive design patterns
- Consistent color scheme
- Clear visual feedback

## Error Handling

The UI handles various states:
- File upload errors
- API communication errors
- Loading states
- Empty states
- Invalid file types

## Development

1. Start development server:
```bash
npm run dev
```

2. Build for production:
```bash
npm run build
```

3. Preview production build:
```bash
npm run preview
```

## Type Safety

- Full TypeScript implementation
- Interface definitions for API responses
- Prop type definitions for components
- Strict null checks enabled

## Performance

- Vite for fast development and builds
- Lazy loading of components
- Optimized Material-UI imports
- Efficient state management

## Browser Support

- Modern browsers (Chrome, Firefox, Safari, Edge)
- Responsive design for mobile devices
- Progressive enhancement

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request