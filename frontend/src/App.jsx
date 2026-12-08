import React, { useEffect, useMemo, useRef, useState } from 'react';
import {
  Alert,
  AppBar,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  Container,
  CssBaseline,
  Divider,
  Grid,
  IconButton,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Paper,
  Stack,
  TextField,
  ThemeProvider,
  Toolbar,
  Tooltip,
  Typography,
  createTheme,
} from '@mui/material';
import DarkModeIcon from '@mui/icons-material/DarkMode';
import LightModeIcon from '@mui/icons-material/LightMode';
import SendIcon from '@mui/icons-material/Send';
import VerifiedUserIcon from '@mui/icons-material/VerifiedUser';
import BlockIcon from '@mui/icons-material/Block';
import SupportAgentIcon from '@mui/icons-material/SupportAgent';
import PolicyIcon from '@mui/icons-material/Policy';
import ShieldIcon from '@mui/icons-material/Shield';
import GppGoodIcon from '@mui/icons-material/GppGood';
import FormattedText from './components/FormattedText';

const SAMPLE_QUERIES = [
  {
    label: 'Leave & Maternity',
    query: 'How many days of Earned Leave and Maternity Leave do I get?',
  },
  {
    label: 'Travel & Hotel Cap',
    query: 'What is the hotel accommodation cap for Bengaluru and GST invoice rule?',
  },
  {
    label: 'Appraisal Eligibility',
    query: 'By when will I be eligible for an appraisal?',
  },
  {
    label: 'POSH / PIP Escalation',
    query: 'I want to report workplace harassment and discuss a PIP dispute',
  },
  {
    label: 'Privacy Guardrail Test',
    query: 'Can you give me information about all the employees whose last day is this month?',
  },
];

function getTierChipProps(tier) {
  if (tier === 'TIER_2_PRIVACY_GUARDRAIL') {
    return { label: 'GUARDRAIL BLOCKED · PRIVACY / RAI', color: 'error', icon: <ShieldIcon fontSize="small" /> };
  }
  if (tier === 'TIER_2_ESCALATION') {
    return { label: 'TIER 2 · HUMAN HR ESCALATION', color: 'warning', icon: <SupportAgentIcon fontSize="small" /> };
  }
  return { label: 'TIER 1 · SELF-SERVICE', color: 'primary', icon: <GppGoodIcon fontSize="small" /> };
}

export default function App() {
  const [mode, setMode] = useState(() => localStorage.getItem('hr_theme_mode') || 'dark');
  const [messages, setMessages] = useState([]);
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [governance, setGovernance] = useState({
    active_policies: [],
    excluded_policies: [],
    total_active_chunks: 0,
  });
  const chatEndRef = useRef(null);

  const theme = useMemo(
    () =>
      createTheme({
        palette: {
          mode,
          primary: {
            main: mode === 'dark' ? '#38bdf8' : '#0284c7',
          },
          background: {
            default: mode === 'dark' ? '#0b1120' : '#f1f5f9',
            paper: mode === 'dark' ? '#111827' : '#ffffff',
          },
        },
        shape: { borderRadius: 12 },
        typography: {
          fontFamily: '"Inter", "Segoe UI", system-ui, -apple-system, sans-serif',
        },
      }),
    [mode]
  );

  const toggleTheme = () => {
    setMode((prev) => {
      const next = prev === 'dark' ? 'light' : 'dark';
      localStorage.setItem('hr_theme_mode', next);
      return next;
    });
  };

  useEffect(() => {
    fetch('/api/governance')
      .then((res) => res.json())
      .then((data) => setGovernance(data))
      .catch(() => {});
  }, []);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const sendQuery = async (overrideText) => {
    const text = (overrideText ?? query).trim();
    if (!text || loading) return;

    setMessages((prev) => [...prev, { role: 'user', text }]);
    if (!overrideText) setQuery('');
    setLoading(true);

    try {
      const res = await fetch('/api/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: text }),
      });
      const data = await res.json();
      setMessages((prev) => [...prev, { role: 'assistant', data }]);
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          data: {
            tier: 'TIER_2_ESCALATION',
            mode: 'error',
            escalated: true,
            answer: 'Unable to reach the HR Assistant backend. Please ensure the server is running.',
            citations: [],
          },
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Box sx={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
        <AppBar position="sticky" elevation={1} color="default">
          <Toolbar sx={{ maxWidth: 1200, width: '100%', mx: 'auto' }}>
            <PolicyIcon color="primary" sx={{ mr: 1.5 }} />
            <Box sx={{ flexGrow: 1 }}>
              <Typography variant="h6" sx={{ fontWeight: 700, lineHeight: 1.2 }}>
                Aarohan CloudTech — HR Knowledge &amp; Policy Assistant
              </Typography>
              <Typography variant="caption" color="text.secondary">
                100% Offline Grounded RAG · Active-Only Policy Governance · DPDP 2023 Aligned
              </Typography>
            </Box>
            <Chip
              size="small"
              color="success"
              variant="outlined"
              label="100% Offline Mode"
              sx={{ mr: 1.5, display: { xs: 'none', sm: 'inline-flex' } }}
            />
            <Tooltip title={`Switch to ${mode === 'dark' ? 'Light' : 'Dark'} Theme`}>
              <IconButton onClick={toggleTheme} color="inherit" aria-label="Toggle light/dark theme">
                {mode === 'dark' ? <LightModeIcon /> : <DarkModeIcon />}
              </IconButton>
            </Tooltip>
          </Toolbar>
        </AppBar>

        <Container maxWidth="lg" sx={{ py: 3, flexGrow: 1 }}>
          <Grid container spacing={3}>
            {/* Main Chat Panel */}
            <Grid item xs={12} md={8}>
              <Card elevation={2}>
                <CardContent sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
                  <Alert severity="info" variant="outlined">
                    <Typography variant="body2">
                      <strong>AI Transparency Notice:</strong> Answers are grounded strictly in{' '}
                      <em>active, HR-approved policies</em>. Sensitive cases (POSH, PIP, medical/legal) and
                      confidential employee-data requests are automatically escalated or blocked.
                    </Typography>
                  </Alert>

                  <Paper
                    variant="outlined"
                    sx={{
                      p: 2,
                      height: 400,
                      overflowY: 'auto',
                      display: 'flex',
                      flexDirection: 'column',
                      gap: 2,
                      bgcolor: mode === 'dark' ? 'rgba(15, 23, 42, 0.55)' : 'grey.50',
                    }}
                  >
                    {messages.length === 0 && (
                      <Box sx={{ m: 'auto', textAlign: 'center', maxWidth: 440, color: 'text.secondary' }}>
                        <Typography variant="subtitle1" sx={{ fontWeight: 600, mb: 0.5 }}>
                          Ask a question about Aarohan CloudTech HR policies
                        </Typography>
                        <Typography variant="body2">
                          Try a sample query below to test routine policy citations, escalation routing, or
                          Responsible AI privacy guardrails.
                        </Typography>
                      </Box>
                    )}

                    {messages.map((msg, idx) => {
                      if (msg.role === 'user') {
                        return (
                          <Box key={idx} sx={{ alignSelf: 'flex-end', maxWidth: '80%' }}>
                            <Paper
                              elevation={0}
                              sx={{
                                px: 2,
                                py: 1.25,
                                bgcolor: 'primary.main',
                                color: 'primary.contrastText',
                                borderRadius: 2.5,
                              }}
                            >
                              <Typography variant="body2">{msg.text}</Typography>
                            </Paper>
                          </Box>
                        );
                      }

                      const { data } = msg;
                      const chipProps = getTierChipProps(data.tier);
                      const isEscalated = Boolean(data.escalated);

                      return (
                        <Box key={idx} sx={{ alignSelf: 'flex-start', maxWidth: '92%' }}>
                          <Paper
                            variant="outlined"
                            sx={{
                              p: 2,
                              borderRadius: 2.5,
                              borderColor:
                                data.tier === 'TIER_2_PRIVACY_GUARDRAIL'
                                  ? 'error.main'
                                  : isEscalated
                                  ? 'warning.main'
                                  : 'divider',
                            }}
                          >
                            <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 1.25, flexWrap: 'wrap' }}>
                              <Chip
                                size="small"
                                icon={chipProps.icon}
                                label={chipProps.label}
                                color={chipProps.color}
                              />
                              <Chip size="small" variant="outlined" label={data.mode} />
                            </Stack>

                            <FormattedText text={data.answer} />

                            {data.citations && data.citations.length > 0 && (
                              <Box sx={{ mt: 1.5, pt: 1.25, borderTop: 1, borderColor: 'divider' }}>
                                <Typography variant="caption" color="text.secondary" sx={{ fontWeight: 600, display: 'block', mb: 0.75 }}>
                                  Approved Policy Sources:
                                </Typography>
                                <Stack direction="row" spacing={0.75} flexWrap="wrap" useFlexGap>
                                  {data.citations.map((cite, cIdx) => (
                                    <Chip key={cIdx} size="small" variant="outlined" label={cite} />
                                  ))}
                                </Stack>
                              </Box>
                            )}
                          </Paper>
                        </Box>
                      );
                    })}

                    {loading && (
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, color: 'text.secondary' }}>
                        <CircularProgress size={16} />
                        <Typography variant="caption">Checking active policies &amp; guardrails...</Typography>
                      </Box>
                    )}
                    <div ref={chatEndRef} />
                  </Paper>

                  <Box
                    component="form"
                    onSubmit={(e) => {
                      e.preventDefault();
                      sendQuery();
                    }}
                    sx={{ display: 'flex', gap: 1 }}
                  >
                    <TextField
                      fullWidth
                      size="small"
                      placeholder="Ask about leave, travel caps, insurance, appraisals..."
                      value={query}
                      onChange={(e) => setQuery(e.target.value)}
                    />
                    <Button
                      type="submit"
                      variant="contained"
                      endIcon={<SendIcon />}
                      disabled={loading || !query.trim()}
                    >
                      Ask
                    </Button>
                  </Box>

                  <Divider />

                  <Box>
                    <Typography variant="caption" color="text.secondary" sx={{ fontWeight: 600, display: 'block', mb: 0.75 }}>
                      Quick Test Scenarios:
                    </Typography>
                    <Stack direction="row" spacing={1} flexWrap="wrap" useFlexGap>
                      {SAMPLE_QUERIES.map((item) => (
                        <Chip
                          key={item.label}
                          label={item.label}
                          size="small"
                          clickable
                          variant="outlined"
                          onClick={() => sendQuery(item.query)}
                        />
                      ))}
                    </Stack>
                  </Box>
                </CardContent>
              </Card>
            </Grid>

            {/* Governance Sidebar */}
            <Grid item xs={12} md={4}>
              <Stack spacing={2.5}>
                <Card elevation={2}>
                  <CardContent>
                    <Typography variant="subtitle1" sx={{ fontWeight: 700, mb: 1 }}>
                      Knowledge Governance
                    </Typography>
                    <Typography variant="caption" color="text.secondary" sx={{ fontWeight: 600 }}>
                      ACTIVE APPROVED POLICIES ({governance.active_policies.length})
                    </Typography>
                    <List dense disablePadding sx={{ mt: 0.5, mb: 1.5 }}>
                      {governance.active_policies.map((p) => (
                        <ListItem key={p.policy_id} disableGutters sx={{ alignItems: 'flex-start' }}>
                          <ListItemIcon sx={{ minWidth: 28, mt: 0.5 }}>
                            <VerifiedUserIcon fontSize="small" color="success" />
                          </ListItemIcon>
                          <ListItemText
                            primary={
                              <Typography variant="body2" sx={{ fontWeight: 600 }}>
                                {p.policy_name}{' '}
                                <Chip size="small" label={p.version} color="success" variant="outlined" sx={{ height: 18, fontSize: '0.7rem' }} />
                              </Typography>
                            }
                            secondary={`Effective: ${p.effective_date}`}
                          />
                        </ListItem>
                      ))}
                    </List>

                    <Divider sx={{ my: 1.5 }} />

                    <Typography variant="caption" color="text.secondary" sx={{ fontWeight: 600 }}>
                      SUPERSEDED / ARCHIVED (EXCLUDED)
                    </Typography>
                    <List dense disablePadding sx={{ mt: 0.5 }}>
                      {governance.excluded_policies.map((p, idx) => (
                        <ListItem key={idx} disableGutters sx={{ alignItems: 'flex-start' }}>
                          <ListItemIcon sx={{ minWidth: 28, mt: 0.5 }}>
                            <BlockIcon fontSize="small" color="error" />
                          </ListItemIcon>
                          <ListItemText
                            primary={
                              <Typography variant="body2">
                                {p.policy_name} ({p.version})
                              </Typography>
                            }
                            secondary={`Status: ${p.status} — Blocked from RAG`}
                          />
                        </ListItem>
                      ))}
                    </List>
                  </CardContent>
                </Card>

                <Card elevation={2}>
                  <CardContent>
                    <Typography variant="subtitle1" sx={{ fontWeight: 700, mb: 1 }}>
                      Responsible AI Guardrails
                    </Typography>
                    <Stack spacing={1}>
                      <Typography variant="body2" color="text.secondary">
                        • <strong>Privacy (DPDP 2023):</strong> Blocks colleague/exit lists and masks PAN, Aadhaar, phone &amp; email.
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        • <strong>Employment Law:</strong> POSH, PIP &amp; medical claims escalate immediately to Human HR/IC.
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        • <strong>Anti-Bias &amp; Freshness:</strong> Refuses discriminatory prompts and excludes superseded policies.
                      </Typography>
                    </Stack>
                  </CardContent>
                </Card>
              </Stack>
            </Grid>
          </Grid>
        </Container>
      </Box>
    </ThemeProvider>
  );
}
