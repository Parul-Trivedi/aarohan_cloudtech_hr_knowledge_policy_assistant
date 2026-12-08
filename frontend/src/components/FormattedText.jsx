import React from 'react';
import { Box, Typography } from '@mui/material';

/**
 * Renders inline markdown (**bold**, *italic*, `code`) safely as React elements.
 */
function renderInline(text) {
  const tokenRegex = /(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g;
  const parts = text.split(tokenRegex);

  return parts.map((part, idx) => {
    if (!part) return null;
    if (part.startsWith('**') && part.endsWith('**') && part.length > 4) {
      return (
        <Box component="strong" key={idx} sx={{ fontWeight: 700 }}>
          {part.slice(2, -2)}
        </Box>
      );
    }
    if (part.startsWith('*') && part.endsWith('*') && part.length > 2) {
      return (
        <Box component="em" key={idx} sx={{ fontStyle: 'italic' }}>
          {part.slice(1, -1)}
        </Box>
      );
    }
    if (part.startsWith('`') && part.endsWith('`') && part.length > 2) {
      return (
        <Box
          component="code"
          key={idx}
          sx={{
            px: 0.6,
            py: 0.15,
            borderRadius: 1,
            fontSize: '0.84em',
            fontFamily: 'monospace',
            bgcolor: 'action.hover',
          }}
        >
          {part.slice(1, -1)}
        </Box>
      );
    }
    return <React.Fragment key={idx}>{part}</React.Fragment>;
  });
}

export default function FormattedText({ text }) {
  if (!text) return null;
  const lines = text.split('\n');

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', gap: 0.75 }}>
      {lines.map((rawLine, idx) => {
        const line = rawLine.trim();
        if (!line) return <Box key={idx} sx={{ height: 4 }} />;

        const isBullet = line.startsWith('• ') || line.startsWith('- ');
        const cleanLine = isBullet ? line.slice(2).trim() : line;

        if (isBullet) {
          return (
            <Box key={idx} sx={{ display: 'flex', alignItems: 'flex-start', gap: 1, pl: 0.5 }}>
              <Typography component="span" variant="body2" sx={{ fontWeight: 700, color: 'primary.main', lineHeight: 1.6 }}>
                •
              </Typography>
              <Typography component="div" variant="body2" sx={{ lineHeight: 1.6 }}>
                {renderInline(cleanLine)}
              </Typography>
            </Box>
          );
        }

        return (
          <Typography key={idx} component="div" variant="body2" sx={{ lineHeight: 1.6 }}>
            {renderInline(cleanLine)}
          </Typography>
        );
      })}
    </Box>
  );
}
