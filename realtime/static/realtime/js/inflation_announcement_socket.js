import { createSocket } from "./socket_helper.js";
import { changeInflationStatus } from "/static/timer/js/inflation_announcement.js";

createSocket("/ws/inflation-announcement/", (data) => {
    changeInflationStatus(data.current_inflation)
});