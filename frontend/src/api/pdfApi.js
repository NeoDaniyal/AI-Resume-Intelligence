import api from './api';

export const exportResumePDF = async (resumeData) =>{
    const response = await api.post("/resume-pdf/export", resumeData, {responseType: "blob"})
    return response.data;
}