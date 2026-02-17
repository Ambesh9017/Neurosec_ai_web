import axios, { AxiosInstance } from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

interface IncidentData {
  id: string;
  severity: 'critical' | 'high' | 'medium' | 'low';
  status: string;
  title: string;
  description: string;
  timestamp: string;
  affected_hosts: string[];
  affected_users: string[];
  fidelity_score: number;
  cyber_score: number;
  neuro_score: number;
}

interface AnomalyData {
  id: string;
  type: string;
  confidence: number;
  timestamp: string;
  source: string;
  details: Record<string, any>;
}

class NeuroSecAPI {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: API_URL,
      headers: {
        'Content-Type': 'application/json',
      },
    });
  }

  async getIncidents(): Promise<IncidentData[]> {
    try {
      const response = await this.client.get('/incidents');
      return response.data.incidents || [];
    } catch (error) {
      console.error('Failed to fetch incidents:', error);
      return [];
    }
  }

  async getIncidentById(id: string): Promise<IncidentData | null> {
    try {
      const response = await this.client.get(`/incidents/${id}`);
      return response.data.incident;
    } catch (error) {
      console.error('Failed to fetch incident:', error);
      return null;
    }
  }

  async getAnomalies(): Promise<AnomalyData[]> {
    try {
      const response = await this.client.get('/anomalies');
      return response.data.anomalies || [];
    } catch (error) {
      console.error('Failed to fetch anomalies:', error);
      return [];
    }
  }

  async getStats(): Promise<Record<string, any>> {
    try {
      const response = await this.client.get('/stats');
      return response.data;
    } catch (error) {
      console.error('Failed to fetch stats:', error);
      return {};
    }
  }

  async getAttackGraph(incidentId: string): Promise<Record<string, any>> {
    try {
      const response = await this.client.get(`/incidents/${incidentId}/attack-graph`);
      return response.data.graph;
    } catch (error) {
      console.error('Failed to fetch attack graph:', error);
      return {};
    }
  }

  async getPlaybook(incidentId: string): Promise<string> {
    try {
      const response = await this.client.get(`/incidents/${incidentId}/playbook`);
      return response.data.playbook;
    } catch (error) {
      console.error('Failed to fetch playbook:', error);
      return '';
    }
  }

  async uploadLogs(files: File[]): Promise<{ session_id: string }> {
    try {
      const formData = new FormData();
      files.forEach(file => {
        formData.append('files', file);
      });
      const response = await this.client.post('/ingest', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      return { session_id: response.data.session_id };
    } catch (error) {
      console.error('Failed to upload logs:', error);
      throw error;
    }
  }
}

export const api = new NeuroSecAPI();
export type { IncidentData, AnomalyData };
