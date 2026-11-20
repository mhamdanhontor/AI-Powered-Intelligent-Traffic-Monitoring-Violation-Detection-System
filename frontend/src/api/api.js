import axios from "axios";


const api = axios.create({
    baseURL: "/api",
    timeout: 600000, // 10 minutes timeout for deep neural video analytics
});


api.interceptors.response.use(

    (response) => {

        return response;

    },

    (error) => {

        if (error.response) {

            console.error(
                "API Error:",
                error.response.status,
                error.response.data
            );

        }

        else if (error.request) {

            console.error(
                "API Error: Backend not responding"
            );

        }

        else {

            console.error(
                "API Error:",
                error.message
            );

        }

        return Promise.reject(error);

    }

);


export default api;