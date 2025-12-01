# TypeScript Frontend Development Standards

## Overview
Tiêu chuẩn phát triển cho Frontend Next.js/TypeScript của hệ thống Nhận diện Khuôn mặt.

## Tech Stack
- **Framework**: Next.js 14+ (App Router)
- **Language**: TypeScript 5+
- **UI**: React 18+, Tailwind CSS, Shadcn UI
- **State Management**: React Server Components, nuqs (URL state)
- **Camera**: MediaDevices API, MediaPipe
- **Audio**: Web Audio API

## Code Style

### TypeScript Configuration
- Strict mode enabled
- Use interfaces over types (prefer interfaces)
- Avoid enums (use const objects or maps)
- No `any` types (use `unknown` if needed)

### Naming Conventions
- **Components**: PascalCase (`CameraGuide.tsx`, `TTSPlayer.tsx`)
- **Functions**: camelCase (`detectFace`, `generateTTS`)
- **Files**: lowercase with underscores (`camera.ts`, `tts-client.ts`)
- **Constants**: UPPER_SNAKE_CASE (`MAX_POSES = 5`)
- **Boolean variables**: prefix with `is`, `has`, `can` (`isValid`, `hasCamera`)

### Type Definitions
```typescript
// Prefer interfaces
interface EnrollmentRequest {
  userId: string;
  name: string;
  images: string[]; // base64 encoded
}

interface RecognitionResponse {
  userId: string | null;
  name: string | null;
  confidence: number;
  recognized: boolean;
}

// Avoid enums, use const objects
const PoseType = {
  STRAIGHT: 'straight',
  LEFT: 'left',
  RIGHT: 'right',
  UP: 'up',
  DOWN: 'down',
} as const;

type PoseType = typeof PoseType[keyof typeof PoseType];
```

### Documentation & Comments
- **JSDoc Required**: Tất cả public hooks, utilities, API clients, và components tái sử dụng phải có JSDoc `/** ... */` mô tả chức năng, props, giá trị trả về.
- **Props Documentation**: Component interfaces phải mô tả rõ từng prop (mục đích, kiểu, default). Dùng `/** @default ... */`, `/** @example ... */` khi cần.
- **Server Actions/API Routes**: Ghi chú endpoint, schema kỳ vọng, error handling và side-effects (cookies, headers).
- **MDX/Storybook**: Với UI component trong `components/ui` cần bổ sung usage example trong MDX/Storybook hoặc README ngắn kèm JSDoc.
- **Inline Comments**: Tránh comment dài dòng; chỉ dùng để giải thích logic phức tạp, constraints của browser API, hoặc workaround từ vendor.
- **Keep in Sync**: Khi thay đổi behaviour, phải cập nhật JSDoc và tài liệu liên quan trong cùng PR.

## Project Structure

```
frontend/
├── app/                        # Next.js App Router
│   ├── layout.tsx
│   ├── page.tsx               # Landing page
│   ├── enrollment/
│   │   └── page.tsx          # Enrollment flow
│   ├── recognition/
│   │   └── page.tsx          # Recognition dashboard
│   └── api/                   # API routes (proxy)
│       └── tts/
│           └── route.ts
├── components/
│   ├── ui/                    # Shadcn components
│   ├── CameraGuide.tsx
│   ├── PoseIndicator.tsx
│   └── TTSPlayer.tsx
├── lib/
│   ├── camera.ts
│   ├── face-detection.ts
│   └── tts-client.ts
├── types/
│   ├── enrollment.ts
│   └── recognition.ts
├── hooks/
│   ├── use-camera.ts
│   └── use-tts.ts
├── public/
│   └── manifest.json         # PWA manifest
└── next.config.js
```

## React Patterns

### Server Components (Default)
- Use Server Components by default
- Only use `'use client'` when necessary (Web APIs, interactivity)

```typescript
// app/enrollment/page.tsx (Server Component)
export default async function EnrollmentPage() {
  // Server-side data fetching
  return <EnrollmentClient />;
}
```

### Client Components
```typescript
'use client';

import { useState, useEffect } from 'react';

export function CameraGuide() {
  const [stream, setStream] = useState<MediaStream | null>(null);
  
  useEffect(() => {
    // Camera access logic
    return () => {
      // Cleanup
    };
  }, []);
  
  return <div>Camera Guide</div>;
}
```

### Custom Hooks
```typescript
// hooks/use-camera.ts
import { useState, useEffect, useRef } from 'react';

export function useCamera() {
  const [stream, setStream] = useState<MediaStream | null>(null);
  const [error, setError] = useState<Error | null>(null);
  const videoRef = useRef<HTMLVideoElement>(null);
  
  useEffect(() => {
    async function startCamera() {
      try {
        const mediaStream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: 'user' }
        });
        setStream(mediaStream);
        if (videoRef.current) {
          videoRef.current.srcObject = mediaStream;
        }
      } catch (err) {
        setError(err as Error);
      }
    }
    
    startCamera();
    
    return () => {
      stream?.getTracks().forEach(track => track.stop());
    };
  }, []);
  
  return { stream, error, videoRef };
}
```

## Next.js Best Practices

### App Router Structure
- Use App Router (not Pages Router)
- Server Components by default
- Client Components only when needed

### API Routes (Proxy)
```typescript
// app/api/tts/generate/route.ts
import { NextRequest, NextResponse } from 'next/server';

export async function POST(request: NextRequest) {
  const body = await request.json();
  const { text, language } = body;
  
  // Proxy to backend
  const response = await fetch(`${process.env.BACKEND_URL}/api/tts/generate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text, language })
  });
  
  const audio = await response.arrayBuffer();
  return new NextResponse(audio, {
    headers: { 'Content-Type': 'audio/wav' }
  });
}
```

### Environment Variables
- Use `NEXT_PUBLIC_` prefix for client-side variables
- Use `.env.local` for local development
- Never commit `.env.local`

## Component Patterns

### Component Structure
```typescript
'use client';

import { useState, useEffect } from 'react';
import { Button } from '@/components/ui/button';

interface TTSPlayerProps {
  text: string;
  language?: string;
  onComplete?: () => void;
}

export function TTSPlayer({ text, language = 'vi', onComplete }: TTSPlayerProps) {
  const [isPlaying, setIsPlaying] = useState(false);
  const [audio, setAudio] = useState<HTMLAudioElement | null>(null);
  
  useEffect(() => {
    return () => {
      audio?.pause();
    };
  }, [audio]);
  
  const handlePlay = async () => {
    // TTS logic
  };
  
  return (
    <Button onClick={handlePlay} disabled={isPlaying}>
      {isPlaying ? 'Playing...' : 'Play'}
    </Button>
  );
}
```

### Error Handling
```typescript
'use client';

import { useState } from 'react';
import { toast } from '@/components/ui/toast';

export function EnrollmentForm() {
  const [error, setError] = useState<string | null>(null);
  
  const handleSubmit = async (data: EnrollmentRequest) => {
    try {
      setError(null);
      const response = await fetch('/api/enrollment', {
        method: 'POST',
        body: JSON.stringify(data)
      });
      
      if (!response.ok) {
        throw new Error('Enrollment failed');
      }
      
      toast.success('Enrollment successful');
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Unknown error';
      setError(message);
      toast.error(message);
    }
  };
  
  return (
    <form onSubmit={handleSubmit}>
      {error && <div className="text-red-500">{error}</div>}
      {/* Form fields */}
    </form>
  );
}
```

## Camera Integration

### MediaDevices API
```typescript
// lib/camera.ts
export async function getCameraStream(
  constraints: MediaStreamConstraints = { video: { facingMode: 'user' } }
): Promise<MediaStream> {
  if (!navigator.mediaDevices?.getUserMedia) {
    throw new Error('Camera API not supported');
  }
  
  return navigator.mediaDevices.getUserMedia(constraints);
}

export function stopCameraStream(stream: MediaStream): void {
  stream.getTracks().forEach(track => track.stop());
}

export function captureFrame(video: HTMLVideoElement): string | null {
  const canvas = document.createElement('canvas');
  canvas.width = video.videoWidth;
  canvas.height = video.videoHeight;
  const ctx = canvas.getContext('2d');
  
  if (!ctx) return null;
  
  ctx.drawImage(video, 0, 0);
  return canvas.toDataURL('image/jpeg', 0.9);
}
```

## TTS Client Integration

### TTS Client
```typescript
// lib/tts-client.ts
interface TTSRequest {
  text: string;
  language?: string;
}

export async function generateTTS(request: TTSRequest): Promise<Blob> {
  const response = await fetch('/api/tts/generate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(request)
  });
  
  if (!response.ok) {
    throw new Error('TTS generation failed');
  }
  
  return response.blob();
}

export function playAudio(blob: Blob): Promise<void> {
  return new Promise((resolve, reject) => {
    const audio = new Audio(URL.createObjectURL(blob));
    audio.onended = () => resolve();
    audio.onerror = () => reject(new Error('Audio playback failed'));
    audio.play();
  });
}
```

## State Management

### URL State (nuqs)
```typescript
'use client';

import { useQueryState } from 'nuqs';

export function EnrollmentPage() {
  const [currentPose, setCurrentPose] = useQueryState('pose', {
    defaultValue: 'straight'
  });
  
  return (
    <div>
      <PoseIndicator pose={currentPose} />
      <button onClick={() => setCurrentPose('left')}>Next Pose</button>
    </div>
  );
}
```

### Local State
- Use `useState` for component-local state
- Use `useReducer` for complex state logic
- Minimize state, derive values when possible

## Styling

### Tailwind CSS
- Use utility classes
- Mobile-first approach
- Use CSS variables for theming

```typescript
<div className="flex flex-col items-center justify-center min-h-screen bg-background">
  <h1 className="text-2xl font-bold text-foreground">Enrollment</h1>
</div>
```

### Shadcn UI Components
- Use Shadcn components from `@/components/ui`
- Customize via Tailwind classes
- Follow component API patterns

## Testing

### Component Tests
```typescript
import { render, screen } from '@testing-library/react';
import { TTSPlayer } from '@/components/TTSPlayer';

describe('TTSPlayer', () => {
  it('renders play button', () => {
    render(<TTSPlayer text="Hello" />);
    expect(screen.getByText('Play')).toBeInTheDocument();
  });
});
```

## Performance

### Optimization
- Use `next/image` for images
- Lazy load components with `dynamic`
- Minimize `'use client'` usage
- Use Server Components for data fetching

```typescript
import dynamic from 'next/dynamic';

const CameraGuide = dynamic(() => import('@/components/CameraGuide'), {
  ssr: false,
  loading: () => <div>Loading camera...</div>
});
```

## Security

### Input Validation
- Validate all user inputs
- Sanitize data before sending to backend
- Use TypeScript types for type safety

### CORS
- Configure CORS in Next.js config
- Validate origin in API routes

## Documentation

### Component Documentation
```typescript
/**
 * CameraGuide component for enrollment flow.
 * 
 * Displays camera feed with pose guidance overlay.
 * Automatically captures images when pose is valid.
 * 
 * @param onCapture - Callback when image is captured
 * @param currentPose - Current pose being captured
 */
export function CameraGuide({
  onCapture,
  currentPose
}: CameraGuideProps) {
  // Component implementation
}
```

## References
- Next.js: https://nextjs.org/docs
- TypeScript: https://www.typescriptlang.org/docs/
- React: https://react.dev/
- Tailwind CSS: https://tailwindcss.com/docs
- Shadcn UI: https://ui.shadcn.com/

