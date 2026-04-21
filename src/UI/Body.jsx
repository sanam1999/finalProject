import './App.css';
import { PATHS } from './Constants/Path';
import { Routes, Route } from 'react-router-dom';
import { useState } from 'react';
import Home from './Pages/Home/Home';
import Profile from './Pages/Profile/Profile';
import WebVanarability from './Pages/WebAplication/vanarability';
import NetworkScan from './Pages/NetworkScan/NetworkScan';
import Login from './Pages/Login/Login';
import Singup from './Pages/Login/Singup';
function Body({ type }) {

  return (
    <>
      <Routes>
        <Route path={PATHS.dashboard} element={<Home type={type} />} />
        <Route path="/Profile" element={<Profile />} />
        <Route path={PATHS.webApplicationHacking} element={<WebVanarability />} />
        <Route path={PATHS.networkScanTool} element={<NetworkScan />} />
        <Route path={PATHS.Login} element={<Login />}></Route>
        <Route path={PATHS.Singup} element={<Singup />}></Route>
      </Routes>
    </>
  );
}

export default Body;

