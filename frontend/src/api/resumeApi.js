import api from './api';

export const uploadResume = async (file)=>{
    const formData = new FormData();
    formData.append('file', file);

    const response = await api.post('/resumes/upload', formData)
    return response.data;
}