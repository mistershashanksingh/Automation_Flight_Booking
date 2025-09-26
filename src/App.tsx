import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './components/ui/card';
import { Button } from './components/ui/button';
import { Input } from './components/ui/input';
import { Label } from './components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './components/ui/select';
import { Badge } from './components/ui/badge';
import { Progress } from './components/ui/progress';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './components/ui/tabs';
import { Alert, AlertDescription } from './components/ui/alert';
import { 
  Plane, 
  Play, 
  Download, 
  Eye, 
  Calendar, 
  Clock, 
  DollarSign, 
  User, 
  MapPin, 
  Settings,
  CheckCircle,
  AlertCircle,
  Loader2
} from 'lucide-react';

interface FlightResult {
  airline: string;
  flightNo: string;
  departure: string;
  arrival: string;
  duration: string;
  price: string;
  departure_time: string;
  arrival_time: string;
}

interface RunProgress {
  step: string;
  status: 'pending' | 'running' | 'completed' | 'error';
  message: string;
}

interface RunResult {
  id: string;
  timestamp: string;
  website: string;
  flight: FlightResult;
  screenshot_path: string;
  raw_data: any;
  run_metadata: {
    duration: string;
    browser: string;
    user_agent: string;
  };
}

const STEPS = [
  { id: 'ai_generation', label: 'AI Input Generation', description: 'Generating travel data using AI' },
  { id: 'browser_launch', label: 'Browser Launch', description: 'Opening travel website' },
  { id: 'search', label: 'Flight Search', description: 'Searching for flights' },
  { id: 'selection', label: 'Flight Selection', description: 'Selecting optimal flight' },
  { id: 'form_filling', label: 'Form Filling', description: 'Filling passenger details' },
  { id: 'extraction', label: 'Data Extraction', description: 'Extracting flight information' },
  { id: 'completion', label: 'Completion', description: 'Saving results and screenshots' }
];

function App() {
  const [isRunning, setIsRunning] = useState(false);
  const [progress, setProgress] = useState<RunProgress[]>([]);
  const [currentStep, setCurrentStep] = useState(0);
  const [results, setResults] = useState<RunResult[]>([]);
  const [selectedResult, setSelectedResult] = useState<RunResult | null>(null);
  
  // Form state
  const [website, setWebsite] = useState('makemytrip');
  const [mode, setMode] = useState('ai_generated');
  const [criteria, setCriteria] = useState('lowest_price');
  const [manualInputs, setManualInputs] = useState({
    travel_date: '',
    passenger_name: '',
    email: '',
    phone: ''
  });

  const progressPercentage = (currentStep / STEPS.length) * 100;

  const handleRun = async () => {
    setIsRunning(true);
    setProgress([]);
    setCurrentStep(0);

    try {
      const response = await fetch('/api/run-automation', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          website,
          mode,
          criteria,
          manual_inputs: mode === 'manual' ? manualInputs : null
        })
      });

      if (!response.ok) {
        throw new Error('Automation failed');
      }

      // Simulate real-time progress updates
      const reader = response.body?.getReader();
      const decoder = new TextDecoder();

      while (reader) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value);
        const lines = chunk.split('\n').filter(line => line.startsWith('data: '));
        
        for (const line of lines) {
          try {
            const data = JSON.parse(line.slice(6));
            
            if (data.type === 'progress') {
              setProgress(prev => [...prev, data.progress]);
              setCurrentStep(data.step_index);
            } else if (data.type === 'result') {
              setResults(prev => [data.result, ...prev]);
              setSelectedResult(data.result);
            }
          } catch (e) {
            console.error('Failed to parse SSE data:', e);
          }
        }
      }
    } catch (error) {
      console.error('Automation error:', error);
      setProgress(prev => [...prev, {
        step: 'error',
        status: 'error',
        message: 'Automation failed. Please check your configuration and try again.'
      }]);
    } finally {
      setIsRunning(false);
    }
  };

  const handleDownloadData = (result: RunResult) => {
    const dataStr = JSON.stringify(result, null, 2);
    const dataUri = 'data:application/json;charset=utf-8,'+ encodeURIComponent(dataStr);
    
    const exportFileDefaultName = `flight-booking-${result.id}.json`;
    
    const linkElement = document.createElement('a');
    linkElement.setAttribute('href', dataUri);
    linkElement.setAttribute('download', exportFileDefaultName);
    linkElement.click();
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-indigo-50">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="mb-8 text-center">
          <div className="flex items-center justify-center mb-4">
            <div className="bg-blue-600 p-3 rounded-full mr-4">
              <Plane className="h-8 w-8 text-white" />
            </div>
            <div>
              <h1 className="text-4xl font-bold text-gray-900">AI Flight Booking Automation</h1>
              <p className="text-gray-600 mt-2">Automated flight search and booking using artificial intelligence</p>
            </div>
          </div>
        </div>

        <Tabs defaultValue="run" className="w-full max-w-6xl mx-auto">
          <TabsList className="grid w-full grid-cols-3 mb-8">
            <TabsTrigger value="run" className="flex items-center gap-2">
              <Play className="h-4 w-4" />
              Run Automation
            </TabsTrigger>
            <TabsTrigger value="results" className="flex items-center gap-2">
              <Eye className="h-4 w-4" />
              Results ({results.length})
            </TabsTrigger>
            <TabsTrigger value="config" className="flex items-center gap-2">
              <Settings className="h-4 w-4" />
              Configuration
            </TabsTrigger>
          </TabsList>

          {/* Run Tab */}
          <TabsContent value="run" className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Configuration Card */}
              <Card className="shadow-lg border-0 bg-white/70 backdrop-blur-sm">
                <CardHeader className="pb-4">
                  <CardTitle className="flex items-center gap-2">
                    <Settings className="h-5 w-5 text-blue-600" />
                    Automation Configuration
                  </CardTitle>
                  <CardDescription>
                    Configure your flight search parameters
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div>
                    <Label htmlFor="website">Travel Website</Label>
                    <Select value={website} onValueChange={setWebsite}>
                      <SelectTrigger className="mt-1">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="makemytrip">MakeMyTrip</SelectItem>
                        <SelectItem value="goibibo">Goibibo</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>

                  <div>
                    <Label htmlFor="mode">Input Mode</Label>
                    <Select value={mode} onValueChange={setMode}>
                      <SelectTrigger className="mt-1">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="ai_generated">AI Generated</SelectItem>
                        <SelectItem value="manual">Manual Input</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>

                  <div>
                    <Label htmlFor="criteria">Selection Criteria</Label>
                    <Select value={criteria} onValueChange={setCriteria}>
                      <SelectTrigger className="mt-1">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="lowest_price">Lowest Price</SelectItem>
                        <SelectItem value="shortest_duration">Shortest Duration</SelectItem>
                        <SelectItem value="earliest_departure">Earliest Departure</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>

                  {mode === 'manual' && (
                    <div className="space-y-3 pt-2 border-t">
                      <h4 className="font-medium text-sm text-gray-700">Manual Inputs</h4>
                      <div>
                        <Label htmlFor="travel_date" className="text-sm">Travel Date</Label>
                        <Input
                          id="travel_date"
                          type="date"
                          value={manualInputs.travel_date}
                          onChange={(e) => setManualInputs(prev => ({...prev, travel_date: e.target.value}))}
                          className="mt-1"
                        />
                      </div>
                      <div>
                        <Label htmlFor="passenger_name" className="text-sm">Passenger Name</Label>
                        <Input
                          id="passenger_name"
                          placeholder="John Doe"
                          value={manualInputs.passenger_name}
                          onChange={(e) => setManualInputs(prev => ({...prev, passenger_name: e.target.value}))}
                          className="mt-1"
                        />
                      </div>
                      <div>
                        <Label htmlFor="email" className="text-sm">Email</Label>
                        <Input
                          id="email"
                          type="email"
                          placeholder="test@example.com"
                          value={manualInputs.email}
                          onChange={(e) => setManualInputs(prev => ({...prev, email: e.target.value}))}
                          className="mt-1"
                        />
                      </div>
                      <div>
                        <Label htmlFor="phone" className="text-sm">Phone</Label>
                        <Input
                          id="phone"
                          placeholder="+91 9876543210"
                          value={manualInputs.phone}
                          onChange={(e) => setManualInputs(prev => ({...prev, phone: e.target.value}))}
                          className="mt-1"
                        />
                      </div>
                    </div>
                  )}

                  <Button 
                    onClick={handleRun} 
                    disabled={isRunning}
                    className="w-full bg-blue-600 hover:bg-blue-700 text-white py-3 mt-6"
                  >
                    {isRunning ? (
                      <>
                        <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                        Running Automation...
                      </>
                    ) : (
                      <>
                        <Play className="mr-2 h-4 w-4" />
                        Start Automation
                      </>
                    )}
                  </Button>
                </CardContent>
              </Card>

              {/* Progress Card */}
              <Card className="shadow-lg border-0 bg-white/70 backdrop-blur-sm">
                <CardHeader className="pb-4">
                  <CardTitle className="flex items-center gap-2">
                    <Clock className="h-5 w-5 text-green-600" />
                    Automation Progress
                  </CardTitle>
                  <CardDescription>
                    Real-time progress of the automation process
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  {!isRunning && progress.length === 0 ? (
                    <div className="text-center py-8 text-gray-500">
                      <Plane className="h-12 w-12 mx-auto mb-3 opacity-50" />
                      <p>Click "Start Automation" to begin</p>
                    </div>
                  ) : (
                    <div className="space-y-4">
                      <div className="space-y-2">
                        <div className="flex justify-between text-sm">
                          <span>Overall Progress</span>
                          <span>{Math.round(progressPercentage)}%</span>
                        </div>
                        <Progress value={progressPercentage} className="h-2" />
                      </div>

                      <div className="space-y-3">
                        {STEPS.map((step, index) => {
                          const stepProgress = progress.find(p => p.step === step.id);
                          const isActive = index === currentStep;
                          const isCompleted = index < currentStep;
                          const hasError = stepProgress?.status === 'error';

                          return (
                            <div 
                              key={step.id}
                              className={`flex items-start gap-3 p-3 rounded-lg transition-all duration-300 ${
                                isActive ? 'bg-blue-50 border border-blue-200' : 
                                isCompleted ? 'bg-green-50 border border-green-200' :
                                hasError ? 'bg-red-50 border border-red-200' :
                                'bg-gray-50 border border-gray-200'
                              }`}
                            >
                              <div className="flex-shrink-0 mt-0.5">
                                {hasError ? (
                                  <AlertCircle className="h-5 w-5 text-red-500" />
                                ) : isCompleted ? (
                                  <CheckCircle className="h-5 w-5 text-green-500" />
                                ) : isActive ? (
                                  <Loader2 className="h-5 w-5 text-blue-500 animate-spin" />
                                ) : (
                                  <div className="h-5 w-5 rounded-full border-2 border-gray-300" />
                                )}
                              </div>
                              <div className="flex-1 min-w-0">
                                <p className={`font-medium ${
                                  hasError ? 'text-red-700' :
                                  isCompleted ? 'text-green-700' :
                                  isActive ? 'text-blue-700' : 'text-gray-700'
                                }`}>
                                  {step.label}
                                </p>
                                <p className={`text-sm ${
                                  hasError ? 'text-red-600' :
                                  isCompleted ? 'text-green-600' :
                                  isActive ? 'text-blue-600' : 'text-gray-500'
                                }`}>
                                  {stepProgress?.message || step.description}
                                </p>
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  )}
                </CardContent>
              </Card>
            </div>

            {/* Latest Result Card */}
            {selectedResult && (
              <Card className="shadow-lg border-0 bg-white/70 backdrop-blur-sm">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <CheckCircle className="h-5 w-5 text-green-600" />
                    Latest Result
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <FlightResultCard result={selectedResult} onDownload={handleDownloadData} />
                </CardContent>
              </Card>
            )}
          </TabsContent>

          {/* Results Tab */}
          <TabsContent value="results" className="space-y-6">
            {results.length === 0 ? (
              <Card className="shadow-lg border-0 bg-white/70 backdrop-blur-sm">
                <CardContent className="py-12 text-center">
                  <Eye className="h-12 w-12 mx-auto mb-4 text-gray-400" />
                  <h3 className="text-lg font-medium text-gray-900 mb-2">No Results Yet</h3>
                  <p className="text-gray-500">Run the automation to see flight booking results here.</p>
                </CardContent>
              </Card>
            ) : (
              <div className="space-y-4">
                {results.map((result, index) => (
                  <Card key={result.id} className="shadow-lg border-0 bg-white/70 backdrop-blur-sm">
                    <CardHeader>
                      <CardTitle className="flex items-center justify-between">
                        <span className="flex items-center gap-2">
                          <Badge variant="outline">Run #{results.length - index}</Badge>
                          <span className="text-sm font-normal text-gray-500">
                            {new Date(result.timestamp).toLocaleString()}
                          </span>
                        </span>
                        <Badge variant="outline" className="capitalize">
                          {result.website}
                        </Badge>
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <FlightResultCard result={result} onDownload={handleDownloadData} />
                    </CardContent>
                  </Card>
                ))}
              </div>
            )}
          </TabsContent>

          {/* Configuration Tab */}
          <TabsContent value="config" className="space-y-6">
            <Card className="shadow-lg border-0 bg-white/70 backdrop-blur-sm">
              <CardHeader>
                <CardTitle>System Configuration</CardTitle>
                <CardDescription>
                  Environment variables and system settings
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <Alert>
                  <AlertCircle className="h-4 w-4" />
                  <AlertDescription>
                    Make sure to set up your environment variables in the backend:
                    <ul className="list-disc list-inside mt-2 space-y-1 text-sm">
                      <li><code>HUGGINGFACE_API_TOKEN</code> - Your Hugging Face API token</li>
                      <li><code>BROWSERBASE_API_KEY</code> - Browserbase API key (if using)</li>
                      <li><code>SCRAPYBARA_API_KEY</code> - Scrapybara API key (if using)</li>
                    </ul>
                  </AlertDescription>
                </Alert>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label>Route</Label>
                    <div className="flex items-center gap-2 p-2 bg-gray-50 rounded">
                      <MapPin className="h-4 w-4 text-gray-500" />
                      <span className="text-sm">Delhi (DEL) → Mumbai (BOM)</span>
                    </div>
                  </div>
                  
                  <div className="space-y-2">
                    <Label>Automation Tools</Label>
                    <div className="text-sm text-gray-600">
                      Browser-use, Scrapybara, Browserbase
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}

function FlightResultCard({ result, onDownload }: { result: RunResult; onDownload: (result: RunResult) => void }) {
  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="space-y-1">
          <p className="text-sm font-medium text-gray-500">Airline</p>
          <p className="font-semibold">{result.flight.airline}</p>
          <p className="text-sm text-gray-600">{result.flight.flightNo}</p>
        </div>
        
        <div className="space-y-1">
          <p className="text-sm font-medium text-gray-500">Departure</p>
          <p className="font-semibold">{result.flight.departure_time}</p>
          <p className="text-sm text-gray-600">{result.flight.departure}</p>
        </div>
        
        <div className="space-y-1">
          <p className="text-sm font-medium text-gray-500">Arrival</p>
          <p className="font-semibold">{result.flight.arrival_time}</p>
          <p className="text-sm text-gray-600">{result.flight.arrival}</p>
        </div>
        
        <div className="space-y-1">
          <p className="text-sm font-medium text-gray-500">Price & Duration</p>
          <p className="font-semibold text-green-600">{result.flight.price}</p>
          <p className="text-sm text-gray-600">{result.flight.duration}</p>
        </div>
      </div>

      <div className="flex items-center gap-3 pt-4 border-t">
        <Button variant="outline" size="sm" onClick={() => onDownload(result)}>
          <Download className="h-4 w-4 mr-2" />
          Download JSON
        </Button>
        
        <Button variant="outline" size="sm">
          <Eye className="h-4 w-4 mr-2" />
          View Screenshot
        </Button>
        
        <div className="flex-1" />
        
        <div className="text-xs text-gray-500">
          Duration: {result.run_metadata.duration} | Browser: {result.run_metadata.browser}
        </div>
      </div>
    </div>
  );
}

export default App;