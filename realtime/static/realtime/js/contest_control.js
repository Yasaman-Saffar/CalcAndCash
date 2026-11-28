import { createSocket } from "./socket_helper.js";

const socket = createSocket("/ws/contest-control/", (data) => {
    if (data.type === "FORCE_REFRESH") {
        socket.close();
        setTimeout(() => window.location.reload(), 300);
    }
});