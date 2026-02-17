import React, { createContext, useContext, useEffect, useState } from "react";

const ClassroomContext = createContext();

export function ClassroomProvider({ children }) {
  const [classroom, setClassroom] = useState(
    localStorage.getItem("selectedClassroom") || "A101"
  );
  const [rooms, setRooms] = useState([]);
  const [roomsLoading, setRoomsLoading] = useState(true);
  const [roomsError, setRoomsError] = useState(null);

  const updateClassroom = (value) => {
    setClassroom(value);
    localStorage.setItem("selectedClassroom", value);
  };

  useEffect(() => {
    let isMounted = true;

    async function fetchRooms() {
      try {
        setRoomsLoading(true);
        const response = await fetch("http://localhost:8000/rooms");
        if (!response.ok) {
          throw new Error("Failed to fetch rooms");
        }

        const data = await response.json();
        const roomList = Object.entries(data || {}).map(([id, info]) => ({
          id,
          ...info
        }));
        roomList.sort((a, b) => a.id.localeCompare(b.id));

        if (isMounted) {
          setRooms(roomList);
          setRoomsError(null);
          setRoomsLoading(false);

          if (roomList.length > 0 && !roomList.some((room) => room.id === classroom)) {
            updateClassroom(roomList[0].id);
          }
        }
      } catch (err) {
        if (isMounted) {
          setRoomsError(err.message);
          setRoomsLoading(false);
        }
      }
    }

    fetchRooms();

    return () => {
      isMounted = false;
    };
  }, []);

  return (
    <ClassroomContext.Provider
      value={{
        classroom,
        setClassroom: updateClassroom,
        rooms,
        roomsLoading,
        roomsError
      }}
    >
      {children}
    </ClassroomContext.Provider>
  );
}

export function useClassroom() {
  return useContext(ClassroomContext);
}
