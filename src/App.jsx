import { BrowserRouter, Routes, Route } from "react-router-dom";
import "slick-carousel/slick/slick.css";
import "slick-carousel/slick/slick-theme.css";

import Dashboard from "./pages/Dashboard";
import Login from "./pages/Login";
import Register from "./pages/Register";
import LostFoundHome from "./pages/lostfound/LostFoundHome";
import ReportLost from "./pages/lostfound/ReportLost";
import ReportFound from "./pages/lostfound/ReportFound";
import ProtectedRoute from "./components/ProtectedRoute";
import Matches from "./pages/lostfound/Matches";
import ClaimItem from "./pages/lostfound/ClaimItem";
import OwnerClaims from "./pages/lostfound/OwnerClaims";
import BorrowLendHome from "./pages/borrowlend/BorrowLendHome";
import LendItem from "./pages/borrowlend/LendItem";
import BorrowRequests from "./pages/borrowlend/BorrowRequests";
import MyBorrowed from "./pages/borrowlend/MyBorrowed";
import EventsDashboard from "./pages/EventsDashboard";
import MyCertificates from "./pages/certificates/MyCertificates";
import VerifyCertificate from "./pages/certificates/VerifyCertificate";
import CertificatePreview from "./pages/certificates/CertificatePreview";
import BrowseRides from "./pages/BrowseRides";
import CreateRide from "./pages/CreateRide";
import MyRides from "./pages/MyRides";
import RideDetail from "./pages/RideDetail";

import { ToastContainer } from "react-toastify";
import "react-toastify/dist/ReactToastify.css";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/dashboard/borrow-lend" element={<BorrowLendHome />} />
        <Route path="/dashboard/lend-item" element={<LendItem />} />
        <Route path="/dashboard/borrow-requests" element={<BorrowRequests />} />
        <Route path="/dashboard/my-borrowed" element={<MyBorrowed />} />
        <Route path="/dashboard/events" element={<EventsDashboard />} />
        <Route path="/verify" element={<VerifyCertificate />} />
        <Route
          path="/dashboard/certificates"
          element={
            <ProtectedRoute>
              <MyCertificates />
            </ProtectedRoute>
          }
        />
        <Route
          path="/dashboard/certificates/:certId"
          element={
            <ProtectedRoute>
              <CertificatePreview />
            </ProtectedRoute>
          }
        />

        <Route
          path="/dashboard/lost-found"
          element={
            <ProtectedRoute>
              <LostFoundHome />
            </ProtectedRoute>
          }
        />
        <Route
          path="/dashboard/lost-found/report-lost"
          element={
            <ProtectedRoute>
              <ReportLost />
            </ProtectedRoute>
          }
        />
        <Route
          path="/dashboard/lost-found/report-found"
          element={
            <ProtectedRoute>
              <ReportFound />
            </ProtectedRoute>
          }
        />
        <Route
          path="/dashboard/lost-found/matches"
          element={
            <ProtectedRoute>
              <Matches />
            </ProtectedRoute>
          }
        />
        <Route
          path="/dashboard/lost-found/claim"
          element={
            <ProtectedRoute>
              <ClaimItem />
            </ProtectedRoute>
          }
        />
        <Route
          path="/dashboard/lost-found/owner-claims"
          element={
            <ProtectedRoute>
              <OwnerClaims />
            </ProtectedRoute>
          }
        />

        {/* Ride Share */}
        <Route
          path="/dashboard/ride-share"
          element={
            <ProtectedRoute>
              <BrowseRides />
            </ProtectedRoute>
          }
        />
        <Route
          path="/dashboard/ride-share/create"
          element={
            <ProtectedRoute>
              <CreateRide />
            </ProtectedRoute>
          }
        />
        <Route
          path="/dashboard/ride-share/my-rides"
          element={
            <ProtectedRoute>
              <MyRides />
            </ProtectedRoute>
          }
        />
        <Route
          path="/dashboard/ride-share/ride/:id"
          element={
            <ProtectedRoute>
              <RideDetail />
            </ProtectedRoute>
          }
        />
      </Routes>
    </BrowserRouter>

          
  );
}

export default App;