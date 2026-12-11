class Solution {
    public boolean judgeCircle(String moves) {
        int U=0,D=0,L=0,R=0;
        // for(int i=0;i<moves.length();i++){
        //     if(moves.charAt(i)=='U'){
        //         mag+=1;
        //     }else if(moves.charAt(i)=='D'){
        //         mag-=1;
        //     }else if(moves.charAt(i)=='R'){
        //         mag+=2;
        //     }else if(moves.charAt(i)=='L'){
        //         mag-=2;
        //     }
        // }
        for(int i=0;i<moves.length();i++){
            if(moves.charAt(i)=='U'){
                U+=1;
            }else if(moves.charAt(i)=='D'){
                D+=1;
            }else if(moves.charAt(i)=='R'){
                R+=1;
            }else if(moves.charAt(i)=='L'){
                L+=1;
            }
        }
        int UD= U-D;
        int LR= R-L;
        if(UD==0 && LR==0){
            return true;
        }else{
            return false;
        }

    }
}
